<?php
// Weltbande: Räume und Zugprotokoll. Vertrag: vertrag/typen.d.ts (Netz), Verhalten wie vertrag/netz-lokal.js.
// Je Raum in rooms/: CODE.json (Raum), CODE.log (eine Zeile je Eintrag, dient auch als Sperre), CODE.p0..p4 (zuletzt gesehen).
// Gültig ist nur, was CODE.json zählt (n, bytes). Bricht ein Schreiben ab, schneidet der nächste Zug den Rest weg.
ini_set('display_errors', '0');
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
header('X-Content-Type-Options: nosniff');

const ABC = 'ABCDEFGHJKLMNPQRSTUVWXYZ', WEG_NACH = 45, MAX_AKTION = 4000, MAX_EINTRAEGE = 5000, MAX_RAEUME = 3000, TAGE = 7;

function raus($x) { echo json_encode($x, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES); exit; }
function nein($grund) { raus(['ok' => false, 'grund' => $grund]); }
function kaputt($was) { http_response_code(500); raus(['ok' => false, 'grund' => 'offline', 'was' => $was]); }

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') { if (($_GET['a'] ?? '') === 'ping') raus(['ok' => true]); http_response_code(405); nein('nichtErlaubt'); }
$roh = (string) file_get_contents('php://input', false, null, 0, 40001);
if (strlen($roh) > 40000) nein('zuGross');
$in = json_decode($roh, false, 32); // Objekte bleiben Objekte, damit Aktionen unverändert gespeichert werden
if (!is_object($in)) nein('nichtErlaubt');

$dir = __DIR__ . '/rooms';
if (!is_dir($dir)) @mkdir($dir, 0755);
$sperre = "<IfModule mod_authz_core.c>\nRequire all denied\n</IfModule>\n<IfModule !mod_authz_core.c>\nDeny from all\n</IfModule>\n";
if (!is_file("$dir/.htaccess") && @file_put_contents("$dir/.htaccess", $sperre, LOCK_EX) !== strlen($sperre)) kaputt('speicher');

function text($x) { return is_string($x) ? $x : ''; }
function name($x) {
  $s = trim(preg_replace('/[\p{C}\s]+/u', ' ', text($x)) ?? '');
  $s = trim(mb_substr($s, 0, 16, 'UTF-8'));
  return $s === '' ? 'Gast' : $s;
}
function optionen($o) {
  $w = ['modus' => ['welt', 'mission'], 'aufbau' => ['austeilen', 'waehlen'], 'verteidigung' => ['auto', 'selbst']]; $r = [];
  foreach ($w as $k => $erlaubt) { if (!is_object($o) || !in_array($o->$k ?? null, $erlaubt, true)) nein('nichtErlaubt'); $r[$k] = $o->$k; }
  return $r;
}
function schluessel($k) { if (!is_string($k) || !preg_match('/^[0-9a-f]{32}$/D', $k)) nein('nichtErlaubt'); return hash('sha256', $k); }
function gesehen($code, $sitz) { global $dir; @touch("$dir/$code.p$sitz", time()); }
function da($code, $p) {
  global $dir; if ($p['art'] === 'bot') return true;
  $f = "$dir/$code.p{$p['sitz']}"; clearstatcache(true, $f);
  return time() - (int) @filemtime($f) < WEG_NACH;
}
function host($r) { // Host weg? Dann übernimmt der niedrigste anwesende Mensch.
  $erster = null;
  foreach ($r['plaetze'] as $p) if ($p['art'] === 'mensch' && da($r['code'], $p)) { if ($p['sitz'] === $r['host']) return $p['sitz']; $erster ??= $p['sitz']; }
  return $erster ?? $r['host'];
}
function sicht($r) {
  return ['code' => $r['code'], 'version' => $r['version'], 'status' => $r['status'], 'host' => host($r), 'optionen' => $r['optionen'],
    'plaetze' => array_map(fn($p) => ['sitz' => $p['sitz'], 'art' => $p['art'], 'name' => $p['name'], 'farbe' => $p['farbe'], 'da' => da($r['code'], $p)], $r['plaetze'])];
}
function frei($r, $feld) { $weg = array_column($r['plaetze'], $feld); foreach ([0, 1, 2, 3, 4] as $i) if (!in_array($i, $weg, true)) return $i; nein('voll'); }
function setze(&$r, $art, $name, $k) {
  $p = ['sitz' => frei($r, 'sitz'), 'farbe' => frei($r, 'farbe'), 'art' => $art, 'name' => $name, 'k' => $k];
  $r['plaetze'][] = $p; usort($r['plaetze'], fn($a, $b) => $a['sitz'] <=> $b['sitz']); $r['version']++;
  if ($art === 'mensch') gesehen($r['code'], $p['sitz']);
  return $p;
}
/** Sperrt den Raum bis zum Ende der Anfrage. Gibt [Raum, Protokoll-Datei] zurück. */
function oeffnen($code, $schreiben) {
  global $dir;
  if (!is_string($code) || !preg_match('/^[A-Z]{4}$/D', $code)) nein('keinRaum');
  if (!is_file("$dir/$code.log")) nein('keinRaum');
  $h = @fopen("$dir/$code.log", 'r+b'); if (!$h) kaputt('oeffnen');
  if (!flock($h, $schreiben ? LOCK_EX : LOCK_SH)) kaputt('sperre');
  clearstatcache(); if (!is_file("$dir/$code.json")) nein('keinRaum');
  $r = json_decode((string) file_get_contents("$dir/$code.json"), true);
  if (!is_array($r)) kaputt('raum');
  $GLOBALS['offeneSperre'] = $h; // festhalten: schließt PHP die Datei, ist die Sperre weg
  return [$r, $h];
}
function speichern($r) { // erst daneben schreiben, dann tauschen: nie eine halbe Datei
  global $dir; $f = "$dir/{$r['code']}.json"; $j = json_encode($r, JSON_UNESCAPED_UNICODE);
  if ($j === false || @file_put_contents("$f.neu", $j) !== strlen($j) || !@rename("$f.neu", $f)) kaputt('speichern');
}
function platz($r, $z) {
  $k = hash('sha256', text($z->schluessel ?? null));
  foreach ($r['plaetze'] as $p) if ($p['art'] === 'mensch' && $p['sitz'] === ($z->sitz ?? null) && hash_equals($p['k'], $k)) { gesehen($r['code'], $p['sitz']); return $p; }
  nein('keinZugang');
}
/** Alle Zeilen nach Eintrag $ab, als fertiges JSON */
function zeilen($h, $r, $ab) {
  if ($ab >= $r['n']) return [];
  rewind($h); $s = (string) stream_get_contents($h, $r['bytes']);
  if (strlen($s) !== $r['bytes']) kaputt('protokoll');
  return array_slice(explode("\n", rtrim($s, "\n")), $ab);
}
function aufraeumen() {
  global $dir; $alt = time() - TAGE * 86400;
  foreach (glob("$dir/*.log") ?: [] as $f) {
    $b = substr($f, 0, -4);
    if (max((int) @filemtime($f), (int) @filemtime("$b.json")) >= $alt) continue;
    foreach (['.json', '.json.neu', '.p0', '.p1', '.p2', '.p3', '.p4', '.log'] as $e) if (is_file($b . $e)) @unlink($b . $e);
  }
}

$z = is_object($in->z ?? null) ? $in->z : new stdClass;
switch ($in->a ?? '') {
case 'erstellen': {
  $k = schluessel($in->schluessel ?? null); $o = optionen($in->optionen ?? null);
  aufraeumen(); $voll = count(glob("$dir/*.log") ?: []) >= MAX_RAEUME;
  for ($i = 0, $h = false; $i < 50 && !$h; $i++) {
    // Code kommt aus dem Schlüssel: Ging die Antwort verloren, findet der neue Versuch denselben Raum statt einen zweiten anzulegen.
    $w = hash('sha256', "$k $i", true); $code = ''; for ($j = 0; $j < 4; $j++) $code .= ABC[ord($w[$j]) % 24];
    $r = is_file("$dir/$code.json") ? json_decode((string) @file_get_contents("$dir/$code.json"), true) : null;
    foreach ($r['plaetze'] ?? [] as $p) if ($p['art'] === 'mensch' && hash_equals($p['k'], $k)) { gesehen($code, $p['sitz']); raus(['ok' => true, 'zugang' => ['code' => $code, 'sitz' => $p['sitz']], 'raum' => sicht($r)]); }
    if ($voll) { if ($r) continue; kaputt('zuVieleRaeume'); } // erst hier: den eigenen Raum findet man auch, wenn alles voll ist
    $h = @fopen("$dir/$code.log", 'xb'); // x: klappt nur, wenn es den Raum noch nicht gibt
  }
  if (!$h) kaputt('code');
  $r = ['code' => $code, 'version' => 0, 'status' => 'lobby', 'host' => 0, 'optionen' => $o, 'plaetze' => [], 'n' => 0, 'bytes' => 0];
  $p = setze($r, 'mensch', name($in->name ?? null), $k); speichern($r);
  raus(['ok' => true, 'zugang' => ['code' => $code, 'sitz' => $p['sitz']], 'raum' => sicht($r)]);
}
case 'beitreten': {
  $k = schluessel($in->schluessel ?? null);
  [$r] = oeffnen(strtoupper(trim(text($in->code ?? null))), true); $p = null;
  foreach ($r['plaetze'] as $q) if ($q['art'] === 'mensch' && hash_equals($q['k'], $k)) $p = $q; // Antwort ging verloren: gleicher Platz
  if (!$p) { // Gleicher Name, Mensch weg: Platz zurück, auch mitten in der Partie. Aktive Plätze bleiben tabu.
    $name = name($in->name ?? null); $gleich = false;
    foreach ($r['plaetze'] as $i => $q) if ($q['art'] === 'mensch' && mb_strtolower($q['name'], 'UTF-8') === mb_strtolower($name, 'UTF-8')) {
      $gleich = true; if (da($r['code'], $q)) continue;
      $r['plaetze'][$i]['k'] = $k; $p = $r['plaetze'][$i]; $r['version']++; speichern($r); gesehen($r['code'], $p['sitz']); break;
    }
    if (!$p && $gleich && $r['status'] !== 'lobby') nein('nochDa');
  }
  if (!$p) {
    if ($r['status'] !== 'lobby') nein('laeuftSchon');
    if (count($r['plaetze']) >= 5) nein('voll');
    $p = setze($r, 'mensch', name($in->name ?? null), $k); speichern($r);
  }
  raus(['ok' => true, 'zugang' => ['code' => $r['code'], 'sitz' => $p['sitz']], 'raum' => sicht($r)]);
}
case 'holen': {
  [$r, $h] = oeffnen($z->code ?? null, false); platz($r, $z);
  $ab = is_int($in->ab ?? null) ? max(0, $in->ab) : 0;
  $l = zeilen($h, $r, $ab); $raum = json_encode(sicht($r), JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
  echo '{"ok":true,"raum":' . $raum . ',"eintraege":[' . implode(',', $l) . ']}'; exit;
}
case 'anhaengen': {
  $id = $in->id ?? null; $nach = $in->nach ?? null; $sitz = $in->sitz ?? null; $akt = $in->aktion ?? null;
  if (!is_string($id) || !preg_match('/^[\w-]{1,64}$/D', $id) || !is_int($nach) || !is_int($sitz) || !is_object($akt) || !is_string($akt->t ?? null)) nein('nichtErlaubt');
  [$r, $h] = oeffnen($z->code ?? null, true); $ich = platz($r, $z);
  foreach (zeilen($h, $r, 0) as $s) if (strpos($s, "\"id\":\"$id\"") !== false) {
    $e = json_decode($s); if ($e->id === $id && $e->von === $ich['sitz']) { echo '{"ok":true,"eintrag":' . $s . '}'; exit; }
  }
  $start = $akt->t === 'start';
  if ($start ? $r['status'] !== 'lobby' || host($r) !== $ich['sitz'] || count($r['plaetze']) < 2 : $r['status'] === 'lobby') nein('nichtErlaubt');
  $ziel = null; foreach ($r['plaetze'] as $p) if ($p['sitz'] === $sitz) $ziel = $p;
  // Für andere spielen geht nur bei Bots und bei Leuten, die weg sind.
  if (!$ziel || ($sitz !== $ich['sitz'] && $ziel['art'] === 'mensch' && da($r['code'], $ziel))) nein('nichtErlaubt');
  if (strlen(json_encode($akt, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES)) > MAX_AKTION || $r['n'] >= MAX_EINTRAEGE) nein('zuGross');
  if ($nach !== $r['n']) nein('veraltet');
  if ($start && is_array($akt->spieler ?? null) && $akt->spieler) { // jemand kam oder ging genau beim Tippen auf Start
    $s = array_map(fn($x) => $x->sitz ?? null, $akt->spieler); sort($s);
    if ($s !== array_column($r['plaetze'], 'sitz')) nein('veraltet');
  }
  $e = ['nr' => $nach + 1, 'id' => $id, 'sitz' => $sitz, 'von' => $ich['sitz'], 'zufall' => bin2hex(random_bytes(16)), 'zeit' => (int) (microtime(true) * 1000), 'aktion' => $akt];
  $s = json_encode($e, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES); if ($s === false) nein('nichtErlaubt');
  if (!ftruncate($h, $r['bytes']) || fseek($h, $r['bytes']) !== 0 || fwrite($h, "$s\n") !== strlen($s) + 1 || !fflush($h)) kaputt('schreiben');
  $r['n']++; $r['bytes'] += strlen($s) + 1; $r['version']++; if ($start) $r['status'] = 'laeuft';
  speichern($r); echo '{"ok":true,"eintrag":' . $s . '}'; exit;
}
case 'lobby': {
  [$r] = oeffnen($z->code ?? null, true); $ich = platz($r, $z); $chef = host($r) === $ich['sitz'];
  $op = is_object($in->op ?? null) ? $in->op : new stdClass; $t = $op->t ?? '';
  if ($r['status'] !== 'lobby') nein('laeuftSchon');
  if ($t === 'botDazu') {
    if (!$chef) nein('nichtErlaubt'); if (count($r['plaetze']) >= 5) nein('voll');
    $namen = array_column($r['plaetze'], 'name'); for ($i = 1; in_array("Bot $i", $namen, true); $i++);
    setze($r, 'bot', "Bot $i", '');
  } elseif ($t === 'platzFrei') {
    if (!$chef && ($op->sitz ?? null) !== $ich['sitz']) nein('nichtErlaubt');
    $r['plaetze'] = array_values(array_filter($r['plaetze'], fn($p) => $p['sitz'] !== ($op->sitz ?? null))); $r['version']++;
  } elseif ($t === 'optionen') {
    if (!$chef) nein('nichtErlaubt'); $r['optionen'] = optionen($op->optionen ?? null); $r['version']++;
  } elseif ($t === 'ich') {
    $f = $op->farbe ?? null;
    if ($f !== null && !in_array($f, [0, 1, 2, 3, 4], true)) nein('nichtErlaubt');
    foreach ($r['plaetze'] as $p) if ($f !== null && $p['sitz'] !== $ich['sitz'] && $p['farbe'] === $f) nein('nichtErlaubt');
    foreach ($r['plaetze'] as &$p) if ($p['sitz'] === $ich['sitz']) { if ($f !== null) $p['farbe'] = $f; if (isset($op->name)) $p['name'] = name($op->name); }
    unset($p); $r['version']++;
  } else nein('nichtErlaubt');
  speichern($r); raus(['ok' => true, 'raum' => sicht($r)]);
}
default: nein('nichtErlaubt');
}
