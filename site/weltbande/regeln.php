<?php
// Weltbande: Spielregeln und Bots auf dem Server. Zeile für Zeile gleich zu regeln.js und bot.js, test/gleich.test.js vergleicht beide.
// Wer hier etwas ändert, ändert es auch dort. Der volle Stand (Aufträge, Karten, Stapel) verlässt den Server nie, siehe wbSicht().

const WB_VERSION = 1;
const WB_START = [2 => 40, 3 => 35, 4 => 30, 5 => 25];
const WB_SATZ = [4, 6, 8, 10, 12, 15];
const WB_PAARE = [['na', 'au'], ['na', 'af'], ['eu', 'au'], ['as', 'sa'], ['as', 'af']];

class WbFehler extends Exception {}
function wbNein($grund) { throw new WbFehler($grund); }
function wbGanz($n, $min, $max) { return is_int($n) && $n >= $min && $n <= $max; }

/** Zufall aus 32 Hex-Zeichen, gleiche Folge wie vertrag/zufall.js (sfc32) */
class WbZufall {
  private $a; private $b; private $c; private $d;
  function __construct($hex) {
    [$this->a, $this->b, $this->c, $this->d] = array_map('hexdec', str_split($hex, 8));
    for ($i = 0; $i < 12; $i++) $this->u32();
  }
  private function u32() {
    $t = ($this->a + $this->b + $this->d) & 0xFFFFFFFF;
    $this->d = ($this->d + 1) & 0xFFFFFFFF; $this->a = $this->b ^ ($this->b >> 9); $this->b = ($this->c + ($this->c << 3)) & 0xFFFFFFFF;
    $this->c = (($this->c << 21) | ($this->c >> 11)) & 0xFFFFFFFF; $this->c = ($this->c + $t) & 0xFFFFFFFF;
    return $t;
  }
  function bis($n) { $grenze = 4294967296 - (4294967296 % $n); do { $x = $this->u32(); } while ($x >= $grenze); return $x % $n; }
  function wuerfel() { return $this->bis(6) + 1; }
  function mischen($l) { $l = array_values($l); for ($i = count($l) - 1; $i > 0; $i--) { $j = $this->bis($i + 1); $x = $l[$i]; $l[$i] = $l[$j]; $l[$j] = $x; } return $l; }
}

// ---------- Helfer ----------
function wbSatzWert($n) { return $n < 6 ? WB_SATZ[$n] : 15 + 5 * ($n - 5); }
function wbGebieteVon($s, $sitz) { $r = []; foreach ($s['gebiete'] as $id => $g) if ($g['sitz'] === $sitz) $r[] = $id; return $r; }
function wbKontinenteVon($s, $sitz, $K) {
  $r = [];
  foreach ($K['kontinente'] as $k => $bonus) { $alle = true; foreach ($K['gebiete'] as $id => $g) if ($g['kontinent'] === $k && ($s['gebiete'][$id]['sitz'] ?? null) !== $sitz) { $alle = false; break; } if ($alle) $r[] = $k; }
  return $r;
}
function wbVerstaerkung($s, $sitz, $K) {
  $n = max(3, intdiv(count(wbGebieteVon($s, $sitz)), 3)); foreach (wbKontinenteVon($s, $sitz, $K) as $k) $n += $K['kontinente'][$k]; return $n;
}
function wbIstSatz($karten, $K) {
  $echt = []; foreach ($karten as $k) if (isset($K['gebiete'][$k])) $echt[] = $K['gebiete'][$k]['symbol'];
  $arten = count(array_unique($echt)); return count($karten) === 3 && ($arten <= 1 || $arten === count($echt));
}
function wbSaetze($h, $K) {
  $r = []; $n = count($h);
  for ($a = 0; $a < $n; $a++) for ($b = $a + 1; $b < $n; $b++) for ($c = $b + 1; $c < $n; $c++) if (wbIstSatz([$h[$a], $h[$b], $h[$c]], $K)) $r[] = [$h[$a], $h[$b], $h[$c]];
  return $r;
}
/** Alle Gebiete, die über eine Kette eigener Gebiete erreichbar sind, ohne Start */
function wbVerbunden($s, $von, $K) {
  $sitz = $s['gebiete'][$von]['sitz']; $da = [$von => true]; $liste = [$von];
  for ($i = 0; $i < count($liste); $i++) foreach ($K['gebiete'][$liste[$i]]['nachbarn'] as $n) if (!isset($da[$n]) && $s['gebiete'][$n]['sitz'] === $sitz) { $da[$n] = true; $liste[] = $n; }
  return array_slice($liste, 1);
}
/** Index des Spielers in $s['spieler'], sonst null */
function wbI($s, $sitz) { foreach ($s['spieler'] as $i => $p) if ($p['sitz'] === $sitz) return $i; return null; }
function wbDabei($s) { return array_values(array_filter($s['spieler'], function ($p) { return !$p['raus']; })); }
function wbZuZweit($s) { return count($s['spieler']) === 2; }
function wbNaechster($s, $sitz) {
  $l = $s['spieler']; $i = wbI($s, $sitz); $n = count($l);
  for ($k = 1; $k <= $n; $k++) { $p = $l[($i + $k) % $n]; if (!$p['raus']) return $p['sitz']; }
  return $sitz;
}
function wbVoll24() { return ['t' => 'gebiete', 'anzahl' => 24, 'mindestTruppen' => 1]; }
function wbAuftragErfuellt($s, $sitz, $K) {
  $m = $s['spieler'][wbI($s, $sitz)]['mission']; if (!$m) return false;
  if ($m['t'] === 'gegner') return $s['spieler'][wbI($s, $m['sitz'])]['raus'] && !wbGebieteVon($s, $m['sitz']);
  if ($m['t'] === 'gebiete') { $n = 0; foreach ($s['gebiete'] as $g) if ($g['sitz'] === $sitz && $g['truppen'] >= $m['mindestTruppen']) $n++; return $n >= $m['anzahl']; }
  return !array_diff($m['ids'], wbKontinenteVon($s, $sitz, $K));
}
function wbLeer() {
  return ['phase' => 'leer', 'runde' => 0, 'optionen' => ['modus' => 'welt', 'aufbau' => 'austeilen', 'verteidigung' => 'selbst'], 'spieler' => [], 'beginner' => 0, 'amZug' => 0, 'wartetAuf' => null,
    'gebiete' => [], 'neutralVorrat' => 0, 'reserve' => 0, 'kampf' => null, 'eroberungImZug' => false, 'stapel' => [], 'ablage' => [], 'getauschteSaetze' => 0, 'sieger' => []];
}

/** Führt genau einen Eintrag aus. $s = Stand, $ev = Ereignisse */
class WbLauf {
  public $s; public $K; public $w; public $ev = [];
  function __construct($s, $K, $zufall) { $this->s = $s; $this->K = $K; $this->w = new WbZufall($zufall); }

  // ---------- Start und Aufbau ----------
  private function startwurf() {
    $im = array_column(wbDabei($this->s), 'sitz');
    for (;;) {
      $wuerfe = []; foreach ($im as $x) $wuerfe[] = ['sitz' => $x, 'auge' => $this->w->wuerfel()];
      $max = max(array_column($wuerfe, 'auge')); $this->ev[] = ['t' => 'startwurf', 'wuerfe' => $wuerfe]; $im = [];
      foreach ($wuerfe as $x) if ($x['auge'] === $max) $im[] = $x['sitz'];
      if (count($im) === 1) return $im[0];
    }
  }
  private function starten($a) {
    $s = &$this->s; $o = $a['optionen'] ?? null; $l = $a['spieler'] ?? null;
    if ($s['phase'] !== 'leer') wbNein('laeuftSchon');
    if (($a['regelVersion'] ?? null) !== WB_VERSION) wbNein('alteVersion');
    if (($a['karte'] ?? null) !== $this->K['id']) wbNein('falscheKarte');
    if (!is_array($o) || !in_array($o['modus'] ?? null, ['welt', 'mission'], true) || !in_array($o['aufbau'] ?? null, ['austeilen', 'waehlen'], true) || !in_array($o['verteidigung'] ?? null, ['auto', 'selbst'], true)) wbNein('optionen');
    if (!is_array($l) || !wbGanz(count($l), 2, 5)) wbNein('spielerzahl');
    foreach ($l as $p) if (!is_array($p) || !wbGanz($p['sitz'] ?? null, 0, 4) || !wbGanz($p['farbe'] ?? null, 0, 4) || !is_string($p['name'] ?? null)) wbNein('spieler');
    if (count(array_unique(array_column($l, 'sitz'))) !== count($l) || count(array_unique(array_column($l, 'farbe'))) !== count($l)) wbNein('spieler');

    $n = count($l); $zwei = $n === 2; $modus = $zwei ? 'welt' : $o['modus'];
    $s['optionen'] = ['modus' => $modus, 'aufbau' => $zwei || $modus === 'mission' ? 'austeilen' : 'waehlen', 'verteidigung' => $o['verteidigung']];
    usort($l, function ($x, $y) { return $x['sitz'] <=> $y['sitz']; });
    foreach ($l as $p) $s['spieler'][] = ['sitz' => $p['sitz'], 'name' => $p['name'], 'farbe' => $p['farbe'], 'bot' => !empty($p['bot']), 'raus' => false, 'vorrat' => WB_START[$n], 'karten' => [], 'mission' => null, 'ausgeschaltetVon' => null];
    $ids = array_keys($this->K['gebiete']); foreach ($ids as $id) $s['gebiete'][$id] = ['sitz' => null, 'truppen' => 0];
    $s['beginner'] = $s['amZug'] = $s['wartetAuf'] = $this->startwurf();

    if ($modus === 'mission') {
      $m = [wbVoll24(), ['t' => 'gebiete', 'anzahl' => 18, 'mindestTruppen' => 2]];
      foreach (WB_PAARE as $p) $m[] = ['t' => 'kontinente', 'ids' => $p];
      foreach ($s['spieler'] as $p) $m[] = ['t' => 'gegner', 'sitz' => $p['sitz']];
      $m = $this->w->mischen($m);
      foreach ($s['spieler'] as $i => $p) $s['spieler'][$i]['mission'] = $m[$i]['t'] === 'gegner' && $m[$i]['sitz'] === $p['sitz'] ? wbVoll24() : $m[$i];
    }
    if ($s['optionen']['aufbau'] === 'austeilen') {
      if ($zwei) $s['neutralVorrat'] = WB_START[2];
      $start = wbI($s, $s['beginner']); $je = $zwei ? 3 : $n;
      foreach ($this->w->mischen($ids) as $i => $id) {
        $p = $zwei && $i % $je === 2 ? null : ($start + $i % $je) % $n;
        $s['gebiete'][$id] = ['sitz' => $p === null ? 'neutral' : $s['spieler'][$p]['sitz'], 'truppen' => 1];
        if ($p === null) $s['neutralVorrat']--; else $s['spieler'][$p]['vorrat']--;
      }
      $s['phase'] = 'aufbauSetzen'; $this->setzRunde($s['beginner']);
    } else $s['phase'] = 'aufbauWaehlen';
    $s['stapel'] = $this->w->mischen(array_merge($ids, ['joker1', 'joker2']));
  }
  private function setzRunde($sitz) {
    $s = &$this->s;
    for ($i = 0; $i < count($s['spieler']); $i++, $sitz = wbNaechster($s, $sitz)) {
      $p = $s['spieler'][wbI($s, $sitz)]; if ($p['raus'] || !$p['vorrat']) continue;
      $s['amZug'] = $s['wartetAuf'] = $sitz; $s['reserve'] = wbZuZweit($s) ? min(2, $p['vorrat']) : 0; return;
    }
    if ($s['optionen']['aufbau'] === 'austeilen' && !wbZuZweit($s)) $s['beginner'] = $this->startwurf();
    elseif ($s['spieler'][wbI($s, $s['beginner'])]['raus']) $s['beginner'] = wbNaechster($s, $s['beginner']);
    $s['runde'] = 1; $this->zugBeginn($s['beginner']);
  }
  private function waehlenWeiter($sitz) {
    $s = &$this->s;
    if (wbGebieteVon($s, null)) $s['amZug'] = $s['wartetAuf'] = wbNaechster($s, $sitz);
    else { $s['phase'] = 'aufbauSetzen'; $this->setzRunde(wbNaechster($s, $sitz)); }
  }

  // ---------- Zug ----------
  private function zugBeginn($sitz) {
    $s = &$this->s; $n = wbVerstaerkung($s, $sitz, $this->K);
    $s['phase'] = 'verstaerken'; $s['amZug'] = $s['wartetAuf'] = $sitz; $s['reserve'] = $n; $s['kampf'] = null; $s['eroberungImZug'] = false;
    $this->ev[] = ['t' => 'zugBeginn', 'sitz' => $sitz, 'truppen' => $n];
  }
  private function naechsterZug() {
    $s = &$this->s; $n = count($s['spieler']); $b = wbI($s, $s['beginner']); $neu = wbNaechster($s, $s['amZug']);
    if ((wbI($s, $neu) - $b + $n) % $n <= (wbI($s, $s['amZug']) - $b + $n) % $n) $s['runde']++;
    $this->zugBeginn($neu);
  }
  private function karteZiehen() {
    $s = &$this->s; if (!$s['eroberungImZug']) return; $s['eroberungImZug'] = false;
    if (!$s['stapel']) { $s['stapel'] = $this->w->mischen($s['ablage']); $s['ablage'] = []; }
    $k = array_pop($s['stapel']); if (!$k) return;
    $s['spieler'][wbI($s, $s['amZug'])]['karten'][] = $k; $this->ev[] = ['t' => 'karteGezogen', 'sitz' => $s['amZug'], 'karte' => $k];
  }
  private function tauschen($sitz, $karten) {
    $s = &$this->s; $i = wbI($s, $sitz); $hand = $s['spieler'][$i]['karten'];
    if (!is_array($karten) || count($karten) !== 3) wbNein('karten');
    $karten = array_values($karten); foreach ($karten as $k) if (!is_string($k) || !in_array($k, $hand, true)) wbNein('karten');
    if (count(array_unique($karten)) !== 3) wbNein('karten');
    if (!wbIstSatz($karten, $this->K)) wbNein('keinSatz');
    $truppen = wbSatzWert($s['getauschteSaetze']++);
    $s['spieler'][$i]['karten'] = array_values(array_diff($hand, $karten)); array_push($s['ablage'], ...$karten); $s['reserve'] += $truppen;
    $this->ev[] = ['t' => 'getauscht', 'sitz' => $sitz, 'karten' => $karten, 'truppen' => $truppen];
    foreach ($karten as $k) if (($s['gebiete'][$k]['sitz'] ?? null) === $sitz) { $s['gebiete'][$k]['truppen'] += 2; $this->ev[] = ['t' => 'gesetzt', 'sitz' => $sitz, 'gebiet' => $k, 'anzahl' => 2]; break; }
  }

  // ---------- Kampf ----------
  private function reihe($n) { $r = []; for ($i = 0; $i < $n; $i++) $r[] = $this->w->wuerfel(); rsort($r); return $r; }
  private function wurf($verteidiger) {
    $s = &$this->s; $von = $s['kampf']['von']; $nach = $s['kampf']['nach'];
    $an = $this->reihe($s['kampf']['angreifer']); $ab = $this->reihe($verteidiger); $va = $vv = 0;
    for ($i = 0; $i < min(count($an), count($ab)); $i++) if ($an[$i] > $ab[$i]) $vv++; else $va++;
    $vorher = $s['gebiete'][$nach]['sitz']; $sitz = $s['amZug'];
    $s['gebiete'][$von]['truppen'] -= $va; $s['gebiete'][$nach]['truppen'] -= $vv; $s['kampf']['verteidiger'] = $verteidiger;
    $this->ev[] = ['t' => 'wurf', 'von' => $von, 'nach' => $nach, 'angriff' => $an, 'abwehr' => $ab, 'verlustAngriff' => $va, 'verlustAbwehr' => $vv];
    if ($s['gebiete'][$nach]['truppen'] > 0) { $s['kampf'] = null; $s['phase'] = 'angreifen'; $s['wartetAuf'] = $sitz; return false; }
    $s['gebiete'][$nach]['sitz'] = $sitz; $s['eroberungImZug'] = true; $s['kampf']['mindestNachruecken'] = $s['kampf']['angreifer']; $s['phase'] = 'nachruecken'; $s['wartetAuf'] = $sitz;
    $this->ev[] = ['t' => 'erobert', 'sitz' => $sitz, 'gebiet' => $nach, 'vorher' => $vorher];
    if (is_int($vorher) && !wbGebieteVon($s, $vorher)) {
      $p = wbI($s, $vorher); $ich = wbI($s, $sitz);
      $s['spieler'][$p]['raus'] = true; $s['spieler'][$p]['ausgeschaltetVon'] = $sitz;
      $s['spieler'][$ich]['karten'] = array_merge($s['spieler'][$ich]['karten'], $s['spieler'][$p]['karten']); $s['spieler'][$p]['karten'] = [];
      $this->ev[] = ['t' => 'ausgeschieden', 'sitz' => $vorher, 'durch' => $sitz];
    }
    return true;
  }
  private function abwehrOhneFrage($ziel) {
    $s = $this->s; if ($s['optionen']['verteidigung'] === 'auto' || $ziel['truppen'] === 1) return true;
    $p = $s['spieler'][wbI($s, is_int($ziel['sitz']) ? $ziel['sitz'] : wbNaechster($s, $s['amZug']))]; return $p['raus'] || $p['bot'];
  }
  private function nachruecken($anzahl) {
    $s = &$this->s; $von = $s['kampf']['von']; $nach = $s['kampf']['nach'];
    $s['gebiete'][$von]['truppen'] -= $anzahl; $s['gebiete'][$nach]['truppen'] += $anzahl;
    $this->ev[] = ['t' => 'bewegt', 'sitz' => $s['amZug'], 'von' => $von, 'nach' => $nach, 'anzahl' => $anzahl];
    $s['kampf'] = null; $s['phase'] = count($s['spieler'][wbI($s, $s['amZug'])]['karten']) >= 6 ? 'pflichtTausch' : 'angreifen';
  }
  private function nachWurf($erobert) {
    if (!$erobert) return; $s = &$this->s; $k = $s['kampf'];
    $probe = $s; $probe['gebiete'][$k['von']]['truppen'] -= $k['mindestNachruecken']; $probe['gebiete'][$k['nach']]['truppen'] += $k['mindestNachruecken']; // Sieg gilt sofort beim Erobern
    if (self::siegerVon($probe, $this->K) || $s['gebiete'][$k['von']]['truppen'] - 1 === $k['mindestNachruecken']) $this->nachruecken($k['mindestNachruecken']);
  }

  // ---------- Ende ----------
  static function siegerVon($s, $K) {
    $l = wbDabei($s); if (count($l) === 1) return [$l[0]['sitz']];
    if ($s['optionen']['modus'] !== 'mission' || in_array($s['phase'], ['leer', 'aufbauWaehlen', 'aufbauSetzen'], true)) return [];
    $r = []; foreach ($l as $p) if (wbAuftragErfuellt($s, $p['sitz'], $K)) $r[] = $p['sitz']; return $r;
  }
  private function aufgeben($sitz) {
    $s = &$this->s; $i = wbI($s, $sitz); $s['spieler'][$i]['raus'] = true; $s['spieler'][$i]['vorrat'] = 0; $this->ev[] = ['t' => 'ausgeschieden', 'sitz' => $sitz, 'durch' => null];
    if (!wbGebieteVon($s, $sitz)) foreach ($s['spieler'] as $j => $q) if ($q['mission'] && $q['mission']['t'] === 'gegner' && $q['mission']['sitz'] === $sitz) $s['spieler'][$j]['mission'] = wbVoll24();
    if (count(wbDabei($s)) === 1) { if ($s['phase'] === 'nachruecken') $this->nachruecken($s['kampf']['mindestNachruecken']); return; }
    if ($s['phase'] === 'verteidigen' && $s['wartetAuf'] === $sitz) return $this->nachWurf($this->wurf(min(2, $s['gebiete'][$s['kampf']['nach']]['truppen'])));
    if ($s['amZug'] !== $sitz) return;
    if ($s['phase'] === 'aufbauWaehlen') return $this->waehlenWeiter($sitz);
    if ($s['phase'] === 'aufbauSetzen') return $this->setzRunde(wbNaechster($s, $sitz));
    if ($s['phase'] === 'nachruecken') $this->nachruecken($s['kampf']['mindestNachruecken']);
    $this->naechsterZug();
  }

  // ---------- Eine Aktion ----------
  private function phase(...$x) { if (!in_array($this->s['phase'], $x, true)) wbNein('falschePhase'); }
  private function gebiet($id) { return is_string($id) && isset($this->s['gebiete'][$id]) ? $this->s['gebiete'][$id] : wbNein('gebiet'); }
  function ausfuehren($sitz, $a) {
    $s = &$this->s; $t = $a['t'] ?? null;
    if ($t === 'start') return $this->starten($a);
    if ($s['phase'] === 'leer') wbNein('nichtGestartet');
    if ($s['phase'] === 'ende') wbNein('vorbei');
    $i = wbI($s, $sitz);
    if ($t === 'aufgeben') { if ($i === null || $s['spieler'][$i]['raus']) wbNein('nichtDabei'); return $this->aufgeben($sitz); }
    if ($sitz !== $s['wartetAuf']) wbNein('nichtDran');
    $von = $a['von'] ?? null; $nach = $a['nach'] ?? null; $anzahl = $a['anzahl'] ?? null; $wuerfel = $a['wuerfel'] ?? null; $id = $a['gebiet'] ?? null;
    switch ($t) {
      case 'waehlen':
        $this->phase('aufbauWaehlen'); if ($this->gebiet($id)['sitz'] !== null) wbNein('besetzt');
        $s['gebiete'][$id] = ['sitz' => $sitz, 'truppen' => 1]; $s['spieler'][$i]['vorrat']--; $this->ev[] = ['t' => 'gesetzt', 'sitz' => $sitz, 'gebiet' => $id, 'anzahl' => 1];
        return $this->waehlenWeiter($sitz);
      case 'setzen':
        $this->phase('aufbauSetzen', 'verstaerken', 'pflichtTausch'); $g = $this->gebiet($id); $e = wbErlaubt($s, $sitz, $this->K)['setzen'];
        if (!$e) wbNein('erstTauschen');
        if (!in_array($id, $e['gebiete'], true)) wbNein('nichtDeins');
        if (!wbGanz($anzahl, 1, $e['max'])) wbNein('anzahl');
        $s['gebiete'][$id]['truppen'] += $anzahl; $this->ev[] = ['t' => 'gesetzt', 'sitz' => $sitz, 'gebiet' => $id, 'anzahl' => $anzahl];
        if ($s['phase'] === 'aufbauSetzen') {
          if ($g['sitz'] === 'neutral') $s['neutralVorrat']--; else { $s['spieler'][$i]['vorrat'] -= $anzahl; if (wbZuZweit($s)) $s['reserve'] -= $anzahl; }
          if (wbZuZweit($s) && ($s['reserve'] || ($g['sitz'] !== 'neutral' && $s['neutralVorrat']))) return;
          return $this->setzRunde(wbNaechster($s, $sitz));
        }
        $s['reserve'] -= $anzahl; if (!$s['reserve']) $s['phase'] = 'angreifen'; return;
      case 'tauschen':
        $this->phase('verstaerken', 'pflichtTausch'); if ($s['phase'] === 'pflichtTausch' && count($s['spieler'][$i]['karten']) <= 4) wbNein('genugGetauscht');
        return $this->tauschen($sitz, $a['karten'] ?? null);
      case 'angreifen':
        $this->phase('angreifen'); $A = $this->gebiet($von); $V = $this->gebiet($nach); $serie = !empty($a['serie']);
        if ($A['sitz'] !== $sitz) wbNein('nichtDeins'); if ($V['sitz'] === $sitz) wbNein('eigenesGebiet');
        if (!in_array($nach, $this->K['gebiete'][$von]['nachbarn'], true)) wbNein('keinNachbar');
        if (!wbGanz($wuerfel, 1, min(3, $A['truppen'] - 1))) wbNein('wuerfel');
        if ($serie && $s['optionen']['verteidigung'] !== 'auto') wbNein('serieNurAuto');
        $s['kampf'] = ['von' => $von, 'nach' => $nach, 'angreifer' => $wuerfel, 'verteidiger' => null, 'mindestNachruecken' => 0];
        if (!$this->abwehrOhneFrage($V)) { $s['phase'] = 'verteidigen'; $s['wartetAuf'] = is_int($V['sitz']) ? $V['sitz'] : wbNaechster($s, $sitz); return; }
        $kampf = $s['kampf'];
        do { $s['kampf'] = $kampf; $erobert = $this->wurf(min(2, $s['gebiete'][$nach]['truppen'])); } while ($serie && !$erobert && $s['gebiete'][$von]['truppen'] > $wuerfel);
        return $this->nachWurf($erobert);
      case 'verteidigen':
        $this->phase('verteidigen'); if (!wbGanz($wuerfel, 1, min(2, $s['gebiete'][$s['kampf']['nach']]['truppen']))) wbNein('wuerfel');
        return $this->nachWurf($this->wurf($wuerfel));
      case 'nachruecken':
        $this->phase('nachruecken'); if (!wbGanz($anzahl, $s['kampf']['mindestNachruecken'], $s['gebiete'][$s['kampf']['von']]['truppen'] - 1)) wbNein('anzahl');
        return $this->nachruecken($anzahl);
      case 'angriffEnde': $this->phase('angreifen'); $this->karteZiehen(); $s['phase'] = 'verlegen'; return;
      case 'verlegen':
        $this->phase('verlegen'); $A = $this->gebiet($von); $N = $this->gebiet($nach);
        if ($A['sitz'] !== $sitz || $N['sitz'] !== $sitz) wbNein('nichtDeins');
        if (!in_array($nach, wbVerbunden($s, $von, $this->K), true)) wbNein('nichtVerbunden');
        if (!wbGanz($anzahl, 1, $A['truppen'] - 1)) wbNein('anzahl');
        $s['gebiete'][$von]['truppen'] -= $anzahl; $s['gebiete'][$nach]['truppen'] += $anzahl; $this->ev[] = ['t' => 'bewegt', 'sitz' => $sitz, 'von' => $von, 'nach' => $nach, 'anzahl' => $anzahl];
        return $this->zugEnde();
      case 'zugEnde': $this->phase('angreifen', 'verlegen'); $this->karteZiehen(); return $this->zugEnde();
      default: wbNein('unbekannt');
    }
  }
  private function zugEnde() { if (!self::siegerVon($this->s, $this->K)) $this->naechsterZug(); }
}

/** Gibt ['stand', 'ereignisse'] oder ['fehler'] zurück */
function wbAnwenden($stand, $sitz, $aktion, $zufall, $K) {
  $L = new WbLauf($stand, $K, $zufall);
  try { $L->ausfuehren($sitz, $aktion); } catch (WbFehler $x) { return ['fehler' => $x->getMessage()]; }
  $s = $L->s; $sieger = WbLauf::siegerVon($s, $K);
  if ($sieger) { $s['phase'] = 'ende'; $s['wartetAuf'] = null; $s['kampf'] = null; $s['reserve'] = 0; $s['sieger'] = $sieger; $L->ev[] = ['t' => 'sieg', 'sitze' => $sieger]; }
  return ['stand' => $s, 'ereignisse' => $L->ev];
}
function wbErlaubt($s, $sitz, $K) {
  $r = ['waehlen' => [], 'setzen' => null, 'tauschen' => null, 'angriffe' => [], 'verteidigen' => null, 'nachruecken' => null, 'verlegen' => [], 'angriffEnde' => false, 'zugEnde' => false];
  if ($s['wartetAuf'] === null || $s['wartetAuf'] !== $sitz) return $r;
  $karten = $s['spieler'][wbI($s, $sitz)]['karten']; $meine = wbGebieteVon($s, $sitz);
  switch ($s['phase']) {
    case 'aufbauWaehlen': $r['waehlen'] = wbGebieteVon($s, null); break;
    case 'aufbauSetzen':
      $r['setzen'] = !wbZuZweit($s) ? ['gebiete' => $meine, 'max' => 1] : ($s['reserve'] ? ['gebiete' => $meine, 'max' => $s['reserve']] : ['gebiete' => wbGebieteVon($s, 'neutral'), 'max' => 1]); break;
    case 'verstaerken': case 'pflichtTausch':
      $pflicht = count($karten) >= 5; $l = $s['phase'] === 'verstaerken' || $pflicht ? wbSaetze($karten, $K) : [];
      if ($l) $r['tauschen'] = ['saetze' => $l, 'pflicht' => $pflicht]; if (!$pflicht) $r['setzen'] = ['gebiete' => $meine, 'max' => $s['reserve']]; break;
    case 'angreifen':
      foreach ($meine as $von) { $t = $s['gebiete'][$von]['truppen']; if ($t > 1) foreach ($K['gebiete'][$von]['nachbarn'] as $nach) if ($s['gebiete'][$nach]['sitz'] !== $sitz) $r['angriffe'][] = ['von' => $von, 'nach' => $nach, 'maxWuerfel' => min(3, $t - 1)]; }
      $r['angriffEnde'] = $r['zugEnde'] = true; break;
    case 'verteidigen': $r['verteidigen'] = ['maxWuerfel' => $s['gebiete'][$s['kampf']['nach']]['truppen'] > 1 ? 2 : 1]; break;
    case 'nachruecken': $r['nachruecken'] = ['min' => $s['kampf']['mindestNachruecken'], 'max' => $s['gebiete'][$s['kampf']['von']]['truppen'] - 1]; break;
    case 'verlegen':
      foreach ($meine as $von) { $max = $s['gebiete'][$von]['truppen'] - 1; if ($max > 0) { $nach = wbVerbunden($s, $von, $K); if ($nach) $r['verlegen'][] = ['von' => $von, 'nach' => $nach, 'max' => $max]; } }
      $r['zugEnde'] = true;
  }
  return $r;
}

// ---------- Was ein Spieler sehen darf ----------
/** Fremde Aufträge fehlen, fremde Karten und der Stapel sind nur noch Fragezeichen. Erst am Ende werden die Aufträge aufgedeckt. */
function wbSicht($s, $sitz) {
  $s['stapel'] = array_fill(0, count($s['stapel']), '?');
  foreach ($s['spieler'] as $i => $p) if ($p['sitz'] !== $sitz) { $s['spieler'][$i]['karten'] = $p['karten'] ? array_fill(0, count($p['karten']), '?') : []; if ($s['phase'] !== 'ende') $s['spieler'][$i]['mission'] = null; }
  return $s;
}
function wbEreignisSicht($ev, $sitz) {
  foreach ($ev as $i => $e) if ($e['t'] === 'karteGezogen' && $e['sitz'] !== $sitz) $ev[$i]['karte'] = null;
  return $ev;
}

// ---------- Bot, gleich zu bot.js. Bekommt nur die Sicht seines Sitzes und kann darum nicht schummeln ----------
class WbBot {
  private $s; private $sitz; private $K; private $w; private $m; private $kont = [];
  function __construct($s, $sitz, $K, $zufall) {
    $this->s = $s; $this->sitz = $sitz; $this->K = $K; $this->w = new WbZufall($zufall); $i = wbI($s, $sitz); $m = $this->m = $i === null ? null : $s['spieler'][$i]['mission'];
    foreach ($K['kontinente'] as $k => $bonus) {
      $alle = []; foreach ($K['gebiete'] as $id => $g) if ($g['kontinent'] === $k) $alle[] = $id;
      $n = 0; $erster = $this->wem($alle[0]); $eins = is_int($erster); foreach ($alle as $id) { if ($this->wem($id) === $sitz) $n++; if ($this->wem($id) !== $erster) $eins = false; }
      $this->kont[$k] = ['bonus' => $bonus, 'zahl' => count($alle), 'n' => $n, 'anteil' => $n / count($alle), 'herr' => $eins ? $erster : null, 'ziel' => $m && $m['t'] === 'kontinente' && in_array($k, $m['ids'], true)];
    }
  }
  private static function chance($a, $v) { return $a < 1 ? 0 : 1 / (1 + exp(-1.7 * ($a - 0.85 * $v - 0.5) / sqrt(0.9 * ($a + $v)))); }
  private function T($id) { return $this->s['gebiete'][$id]['truppen']; }
  private function wem($id) { return $this->s['gebiete'][$id]['sitz'] ?? null; }
  private function K($id) { return $this->kont[$this->K['gebiete'][$id]['kontinent']]; }
  private function feinde($id) { $r = []; foreach ($this->K['gebiete'][$id]['nachbarn'] as $n) if ($this->wem($n) !== $this->sitz) $r[] = $n; return $r; }
  private function beste($l, $f) { $b = $l[0]; $bw = -INF; foreach ($l as $x) { $v = $f($x) + $this->w->bis(1000) / 5000; if ($v > $bw) { $bw = $v; $b = $x; } } return $b; }
  private function wert($id) {
    $k = $this->K($id); $b = $this->wem($id); $m = $this->m; $v = 1 + 1.5 * $k['bonus'] * (($k['n'] + 1) / $k['zahl']) ** 2 + 6 / $k['zahl'];
    if ($k['n'] + 1 === $k['zahl']) $v += 3 * $k['bonus'];
    if ($k['herr'] !== null) $v += 2 * $k['bonus'];
    if ($k['ziel']) $v += 5;
    if (is_int($b)) {
      $rest = count(wbGebieteVon($this->s, $b)); if ($rest <= 3) $v += (4 - $rest) * (2 + count($this->s['spieler'][wbI($this->s, $b)]['karten']));
      if ($m && $m['t'] === 'gegner' && $m['sitz'] === $b) $v += 6;
    } else $v -= 1;
    return $v;
  }
  private function front($id, $dazu) {
    $f = $this->feinde($id); if (!$f) return -5; $angriff = -INF; $druck = 0; $k = $this->K($id);
    foreach ($f as $n) { $angriff = max($angriff, $this->wert($n) * self::chance($this->T($id) + $dazu - 1, $this->T($n))); if (is_int($this->wem($n))) $druck = max($druck, $this->T($n)); }
    $druck -= $this->T($id);
    return $angriff + ($k['herr'] === $this->sitz || ($k['ziel'] && $k['n'] === $k['zahl']) ? $k['bonus'] * min(1.5, max(0, $druck / 3 + 0.5)) : 0);
  }
  function zug() {
    $s = $this->s; $sitz = $this->sitz; $m = $this->m; $G = $this->K['gebiete']; $e = wbErlaubt($s, $sitz, $this->K); $zweiMin = $m && $m['t'] === 'gebiete' && $m['mindestTruppen'] > 1;
    if ($e['waehlen']) return ['t' => 'waehlen', 'gebiet' => $this->beste($e['waehlen'], function ($id) use ($G, $sitz) {
      $k = $this->K($id); $n = count($G[$id]['nachbarn']); $f = count($this->feinde($id));
      return 5 * $k['anteil'] + 8 * $k['bonus'] / ($k['zahl'] ** 1.5) + 0.7 * ($n - $f) + ($k['ziel'] ? 4 : 0) - 0.1 * $f;
    })];
    if ($e['tauschen'] && ($e['tauschen']['pflicht'] || $s['getauschteSaetze'] >= 3)) {
      $mein = function ($l) use ($sitz) { return array_values(array_filter($l, function ($k) use ($sitz) { return $this->wem($k) === $sitz; })); };
      $satz = $this->beste($e['tauschen']['saetze'], function ($l) use ($mein) { return ($mein($l) ? 2 : 0) - 3 * count(array_filter($l, function ($k) { return strpos($k, 'joker') === 0; })); });
      $eigen = $mein($satz); if ($eigen) { $erst = $this->beste($eigen, function ($k) { return $this->front($k, 2); }); $satz = array_merge([$erst], array_values(array_diff($satz, [$erst]))); }
      return ['t' => 'tauschen', 'karten' => $satz];
    }
    if ($e['setzen']) {
      $gebiete = $e['setzen']['gebiete']; $max = $e['setzen']['max'];
      if ($this->wem($gebiete[0]) === 'neutral') return ['t' => 'setzen', 'anzahl' => 1, 'gebiet' => $this->beste($gebiete, function ($id) use ($G, $sitz) {
        $fremd = $mein = 0; foreach ($G[$id]['nachbarn'] as $n) { $x = $this->wem($n); if ($x === $sitz) $mein++; elseif (is_int($x)) $fremd++; } return $fremd * 2 - $mein - 0.4 * $this->T($id);
      })];
      if ($s['phase'] === 'aufbauSetzen') return ['t' => 'setzen', 'anzahl' => 1, 'gebiet' => $this->beste($gebiete, function ($id) { $k = $this->K($id); return ($this->feinde($id) ? 1 : -5) + 6 * $k['anteil'] + 8 * $k['bonus'] / $k['zahl'] ** 1.5 + ($k['ziel'] ? 3 : 0) - 0.6 * $this->T($id); })];
      if ($zweiMin && count(wbGebieteVon($s, $sitz)) >= $m['anzahl']) { $duenn = array_values(array_filter($gebiete, function ($id) { return $this->T($id) < 2; })); if ($duenn) return ['t' => 'setzen', 'gebiet' => $this->beste($duenn, function () { return 0; }), 'anzahl' => 1]; }
      return ['t' => 'setzen', 'gebiet' => $this->beste($gebiete, function ($id) use ($max) { return $this->front($id, $max); }), 'anzahl' => $max];
    }
    if ($e['verteidigen']) return ['t' => 'verteidigen', 'wuerfel' => $e['verteidigen']['maxWuerfel']];
    if ($e['nachruecken']) {
      $min = $e['nachruecken']['min']; $max = $e['nachruecken']['max']; $von = $s['kampf']['von']; $nach = $s['kampf']['nach']; $a = $this->feinde($von); $b = $this->feinde($nach);
      $bleibt = $zweiMin && $max > $min ? 1 : 0; $n = $max - $bleibt;
      if ($a && !$b) $n = $min;
      elseif ($a && $b) { $fa = $this->front($von, $max); $fb = $this->front($nach, $max); $n = $fa > 1.5 * $fb ? $min : ($this->K($von)['herr'] === $sitz ? (int) ceil($max * 0.7) : $max - $bleibt); }
      return ['t' => 'nachruecken', 'anzahl' => max($min, min($max, $n))];
    }
    if ($s['phase'] === 'angreifen') {
      $b = null; $bw = 0;
      foreach ($e['angriffe'] as $x) {
        $p = self::chance($this->T($x['von']) - 1, $this->T($x['nach'])); $v = $this->wert($x['nach']); $mut = !$s['eroberungImZug'] ? 0.6 : ($v > 8 ? 0.62 : 0.74);
        if ($p < $mut || ($this->T($x['von']) < 4 && $this->T($x['nach']) > 1)) continue;
        $g = $v * $p + $this->w->bis(1000) / 2000; if ($g > $bw) { $bw = $g; $b = $x; }
      }
      return $b ? ['t' => 'angreifen', 'von' => $b['von'], 'nach' => $b['nach'], 'wuerfel' => $b['maxWuerfel']] : ['t' => 'angriffEnde'];
    }
    $innen = []; foreach ($e['verlegen'] as $x) if (!$this->feinde($x['von'])) { $x['nach'] = array_values(array_filter($x['nach'], function ($n) { return (bool) $this->feinde($n); })); if ($x['nach']) $innen[] = $x; }
    if ($innen) {
      $x = $this->beste($innen, function ($x) { return $x['max']; }); $nach = $this->beste($x['nach'], function ($n) use ($x) { return $this->front($n, $x['max']); });
      $anzahl = $zweiMin ? $x['max'] - 1 : $x['max']; if ($anzahl > 0) return ['t' => 'verlegen', 'von' => $x['von'], 'nach' => $nach, 'anzahl' => $anzahl];
    }
    return ['t' => 'zugEnde'];
  }
}
