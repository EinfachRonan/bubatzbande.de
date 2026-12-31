<?php
// Bubatzbande: Konten (Benutzername + Passwort), Profil, Bestwerte, Erfolge und Bestenlisten für alle Spiele.
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
function out($x) { echo json_encode($x, JSON_UNESCAPED_UNICODE); exit; }
function fail($e, $code = 400) { http_response_code($code); out(['e' => $e]); }

$GAMES = [
  'krieg'  => ['asc' => false, 'min' => 1, 'max' => 20000],
  'match'  => ['asc' => false, 'min' => 1, 'max' => 5000],
  'quiz'   => ['asc' => false, 'min' => 1, 'max' => 40000],
  'duell'  => ['asc' => false, 'min' => 1, 'max' => 200000],
  'kg'     => ['asc' => false, 'min' => 1, 'max' => 5000000],
  'bw'     => ['asc' => false, 'min' => 1, 'max' => 100000],
  'ol'     => ['asc' => false, 'min' => 1, 'max' => 1e12],
  'wk'     => ['asc' => false, 'min' => 1, 'max' => 1e12],
  'sm'     => ['asc' => false, 'min' => 1, 'max' => 100000],
  'kz'     => ['asc' => false, 'min' => 1, 'max' => 5000],
  'uf'     => ['asc' => false, 'min' => 1, 'max' => 10000000],
  'kr'     => ['asc' => false, 'min' => 1, 'max' => 100000],
  'schach' => ['asc' => true,  'min' => 5, 'max' => 36000],
  'runner' => ['asc' => false, 'min' => 1, 'max' => 5000000],
  'hof'    => ['asc' => false, 'min' => 1, 'max' => 1e18],
  'drill'  => ['asc' => false, 'min' => 1, 'max' => 100000],
  'ernte'  => ['asc' => false, 'min' => 1, 'max' => 10000000],
  'mm'     => ['asc' => false, 'min' => 1, 'max' => 1000000], // Münz-Mühle: aus dem Konto-Spielstand (khAug)
  'kh'     => ['asc' => false, 'min' => 1, 'max' => 100000], // Kräuterhöhle: kein eigener Bestwert – wird aus dem Konto-Spielstand gelesen (khAug)
];
// Kräuterhöhle (Marios Spiel) meldet keine Bestwerte. Für die Bestenliste wird der Fortschritt aus dem
// Cloud-Spielstand gelesen (nur beim Anzeigen, wird nicht gespeichert): Wert = Kapitel × 100 + Helden.
function khAug(&$d) {
  foreach ($d['users'] as $id => &$u) {
    $x = $u['gs']['kh'] ?? null; if (!$x || !isset($x['d'])) continue;
    $j = json_decode($x['d'], true); if (!is_array($j)) continue;
    $ch = max(1, min(99, (int) ($j['chapter'] ?? 1)));
    $hs = 0; foreach (($j['owned'] ?? []) as $k => $v) if (strpos((string) $k, 'h_') === 0 && $v) $hs++;
    $u['best']['kh'] = ['s' => $ch * 100 + min(99, $hs), 'm' => ['ch' => $ch, 'h' => $hs], 't' => 0];
  }
  unset($u);
  // Münz-Mühle: Wert = höchste Stufe × 100 + beste Münze
  foreach ($d['users'] as $id => &$u) {
    $x = $u['gs']['mm'] ?? null; if (!$x || !isset($x['d'])) continue;
    $j = json_decode($x['d'], true); if (!is_array($j)) continue;
    $lv = max(1, min(9999, (max(1, (int) ($j['world'] ?? 1)) - 1) * 50 + (int) max($j['best'] ?? 1, $j['level'] ?? 1))); $tp = max(0, min(99, (int) ($j['top'] ?? 0)));
    if ($lv < 2 && $tp < 1) continue;
    $u['best']['mm'] = ['s' => $lv * 100 + $tp, 'm' => ['l' => $lv, 't' => $tp], 't' => (int) (($j['t'] ?? 0) / 1000)];
  }
  unset($u);
}
$ACH = ['profil', 'krieg_win', 'krieg_hart', 'krieg_fast', 'krieg_kills', 'match_3', 'match_10', 'match_30', 'match_boss', 'match_25', 'match_50', 'quiz_10', 'quiz_perfekt', 'quiz_party', 'duell_win', 'duell_hart', 'duell_null', 'duell_prost', 'schach_win', 'schach_duelle', 'allrounder', 'runner_20k', 'runner_x20', 'match_100', 'krieg_kampagne', 'krieg_sterne', 'hof_mrd', 'quiz_marathon', 'karten_gold', 'reich', 'duell_meister', 'runner_1000', 'runner_5000', 'runner_gold', 'hof_klick', 'hof_10k', 'hof_mio', 'hof_bande', 'karten_10', 'karte_max', 'karten_alle', 'drill_1', 'drill_10', 'drill_waffen', 'drill_100', 'drill_warp', 'drill_legende', 'ernte_w5', 'ernte_w10', 'ernte_w20', 'ernte_toni', 'ernte_friedhof', 'ernte_head', 'ernte_hacke', 'ernte_kills'];
$AV = ['artur', 'kobold', 'nille', 'geist', 'molly', 'lg3', 'fokuhila', 'kraeuter', 'don', 'koenig', 'allan', 'marwin'];

$dir = __DIR__ . '/data';
if (!is_dir($dir)) {
  @mkdir($dir, 0755);
  @file_put_contents($dir . '/.htaccess', "<IfModule mod_authz_core.c>\nRequire all denied\n</IfModule>\n<IfModule !mod_authz_core.c>\nDeny from all\n</IfModule>\n");
}
if (!is_dir("$dir/img")) @mkdir("$dir/img", 0755);
if (!is_dir($dir) || !is_writable($dir)) fail('storage', 500);
$file = "$dir/accounts.json";

function clean($s, $max) { $s = trim(strip_tags((string) $s)); $s = preg_replace('/\s+/u', ' ', $s); return mb_substr($s, 0, $max); }
function cleanMeta($m) {
  $o = [];
  if (is_array($m)) foreach (array_slice($m, 0, 4, true) as $k => $v) {
    $k = substr(preg_replace('/[^a-z0-9]/i', '', (string) $k), 0, 8);
    if ($k !== '') $o[$k] = is_numeric($v) ? $v + 0 : clean($v, 20);
  }
  return $o;
}
function load($h) { rewind($h); $d = json_decode(stream_get_contents($h), true); if (!is_array($d)) $d = []; $d += ['users' => []]; return $d; }
$FRAMES = ['holz' => 'profil', 'kraut' => 'match_10', 'krone' => 'krieg_win', 'bier' => 'duell_win', 'feuer' => 'runner_1000', 'schach' => 'schach_win', 'quiz' => 'quiz_perfekt',
  'kristall' => 'match_boss', 'hof' => 'hof_mio', 'sammler' => 'karten_10', 'gold' => 10, 'legende' => 20,
  'drache' => 'runner_20k', 'sturm' => 'runner_x20', 'dschungel' => 'match_100', 'kaiser' => 'krieg_kampagne', 'blut' => 'krieg_sterne', 'schatz' => 'hof_mrd',
  'arkan' => 'quiz_marathon', 'holo' => 'karten_gold', 'nordlicht' => 30, 'gott' => -1];
function rhOk($u, $f) {
  $F = $GLOBALS['FRAMES']; if (!is_string($f) || !isset($F[$f])) return false; $n = $F[$f];
  if ($n === -1) $n = count($GLOBALS['ACH']);
  return is_int($n) ? count($u['ach'] ?? []) >= $n : isset($u['ach'][$n]);
}
function rh($u) { $f = $u['rh'] ?? ''; return $f && rhOk($u, $f) ? $f : ''; }
// Kartensammlung & Bandengold liegen direkt im Konto. Karten werden nur zusammengeführt, nie gelöscht.
function metaOf($u) {
  if (isset($u['meta']) && is_array($u['meta'])) return $u['meta'];
  if (isset($u['gs']['meta']['d'])) { $m = json_decode($u['gs']['meta']['d'], true); if (is_array($m) && isset($m['cards'])) return cleanM($m); }
  return null;
}
function cleanM($m) {
  $o = ['bg' => max(0, min(10000000, (int) ($m['bg'] ?? 0))), 'cards' => [], 't' => (int) ($m['t'] ?? 0), 'day' => mb_substr((string) ($m['day'] ?? ''), 0, 24)];
  foreach ((is_array($m['cards'] ?? null) ? $m['cards'] : []) as $k => $c) {
    if (!preg_match('/^[a-z0-9\-]{1,40}$/', (string) $k) || !is_array($c) || count($o['cards']) >= 80) continue;
    $o['cards'][$k] = ['lv' => max(1, min(5, (int) ($c['lv'] ?? 1))), 'n' => max(0, min(9999, (int) ($c['n'] ?? 0)))];
  }
  return $o;
}
function mergeM($s, $c, $own) {
  $c = cleanM($c);
  if (!$s) return $c;
  foreach ($c['cards'] as $k => $y) {
    $x = $s['cards'][$k] ?? null;
    if (!$x || $y['lv'] > $x['lv'] || ($y['lv'] === $x['lv'] && $y['n'] > $x['n'])) $s['cards'][$k] = $y;
  }
  if ($own && $c['t'] >= ($s['t'] ?? 0)) { $s['bg'] = $c['bg']; $s['t'] = $c['t']; }
  if ($c['day'] !== '') $s['day'] = $c['day'];
  return $s;
}
function avOk($a) { return in_array($a, $GLOBALS['AV'], true) ? $a : 'artur'; }
function lite($u, $id) { return ['id' => $id, 'name' => $u['name'], 'av' => avOk($u['av']), 'img' => $u['img'] ?? 0, 'rh' => rh($u), 'nach' => count($u['ach'] ?? []), 'best' => (object) ($u['best'] ?? [])]; }
function full($u, $id) { return lite($u, $id) + ['ach' => (object) ($u['ach'] ?? []), 'since' => $u['t'] ?? 0, 'nfr' => count($u['fr'] ?? [])]; }
function pub($u, $id) { return ['meta' => metaOf($u), 'fr' => $u['fr'] ?? [], 'req' => $u['req'] ?? [], 'sent' => $u['sent'] ?? [], 'id' => $id, 'user' => $u['user'], 'name' => $u['name'], 'av' => avOk($u['av']), 'img' => $u['img'] ?? 0, 'rh' => rh($u), 'best' => (object) ($u['best'] ?? []), 'ach' => (object) ($u['ach'] ?? []), 'stats' => (object) ($u['stats'] ?? []), 'unl' => (object) ($u['unl'] ?? [])]; }
function nameTaken($d, $name, $except) {
  $l = mb_strtolower($name);
  foreach ($d['users'] as $id => $u) if ($id !== $except && (mb_strtolower($u['name']) === $l || $u['ul'] === $l)) return true;
  return false;
}

$a = $_GET['a'] ?? '';
if ($a === 'ping') out(['ok' => 1]);

// Profilbild ausliefern
if ($a === 'img') {
  $id = $_GET['u'] ?? '';
  if (!preg_match('/^[a-f0-9]{12}$/', $id) || !is_file("$dir/img/$id.jpg")) fail('noimg', 404);
  header('Content-Type: image/jpeg'); header('Cache-Control: public, max-age=604800');
  readfile("$dir/img/$id.jpg"); exit;
}

// Spielaufrufe zählen (für „Meistgespielt“ auf der Startseite). Eigene Datei, max. 1 Zählung pro Person und Spiel je 30 Min.
if ($a === 'play' || $a === 'plays') {
  $ph = fopen("$dir/plays.json", 'c+'); if (!$ph) fail('io', 500);
  flock($ph, $a === 'play' ? LOCK_EX : LOCK_SH); rewind($ph);
  $p = json_decode(stream_get_contents($ph), true); if (!is_array($p)) $p = [];
  $p += ['g' => [], 's' => []];
  if ($a === 'play') {
    $g = (string) ($_GET['g'] ?? ''); $now = time();
    if (!preg_match('/^[a-z0-9_-]{2,20}$/', $g) || !is_dir(__DIR__ . "/../$g")) { flock($ph, LOCK_UN); fclose($ph); fail('game'); }
    $p['s'] = array_filter($p['s'], fn($t) => $t > $now - 1800);
    $key = substr(hash('sha256', ($_SERVER['REMOTE_ADDR'] ?? '') . '|' . $g), 0, 16);
    if (!isset($p['s'][$key])) {
      $p['s'][$key] = $now; $day = date('Ymd', $now); $old = (int) date('Ymd', $now - 35 * 86400);
      $G = $p['g'][$g] ?? ['n' => 0, 'd' => []];
      $G['n'] = ($G['n'] ?? 0) + 1; $G['d'][$day] = ($G['d'][$day] ?? 0) + 1;
      foreach (array_keys($G['d']) as $k) if ((int) $k < $old) unset($G['d'][$k]);
      $p['g'][$g] = $G;
      ftruncate($ph, 0); rewind($ph); fwrite($ph, json_encode($p)); fflush($ph);
    }
    flock($ph, LOCK_UN); fclose($ph); out(['ok' => 1]);
  }
  flock($ph, LOCK_UN); fclose($ph);
  $from = (int) date('Ymd', time() - 6 * 86400); $r = [];
  foreach ($p['g'] as $g => $G) { $w = 0; foreach (($G['d'] ?? []) as $k => $v) if ((int) $k >= $from) $w += $v; $r[$g] = ['n' => (int) ($G['n'] ?? 0), 'w' => $w]; }
  out(['g' => (object) $r]);
}

$h = fopen($file, 'c+'); if (!$h) fail('io', 500);

// Einmaliger Neustart (Epoche 2): Bestenlisten, Erfolge, Statistiken und Rahmen auf 0. Vorher wird eine Sicherung angelegt.
const EP = 3;
flock($h, LOCK_EX); $d0 = load($h);
if (($d0['ep'] ?? 1) < EP && filesize($file) > 0) {
  @copy($file, "$dir/backup-ep" . ($d0['ep'] ?? 1) . '-' . date('Ymd-His') . '.json');
  foreach ($d0['users'] as &$u0) { $u0['best'] = []; $u0['ach'] = []; $u0['stats'] = []; $u0['rh'] = ''; unset($u0['gs']['drill']); }
  unset($u0); $d0['ep'] = EP;
  ftruncate($h, 0); rewind($h); fwrite($h, json_encode($d0, JSON_UNESCAPED_UNICODE)); fflush($h);
}
// Einmaliger Neustart nur für den Galaxie-Bohrer (für alle Spieler): Spielstand, Bestwert, Bohrer-Erfolge und -Statistiken weg. Mit Sicherung.
const DEP = 2;
if (($d0['dep'] ?? 0) < DEP && filesize($file) > 0) {
  @copy($file, "$dir/backup-drill" . DEP . '-' . date('Ymd-His') . '.json');
  foreach ($d0['users'] as &$u1) {
    unset($u1['gs']['drill'], $u1['best']['drill']);
    foreach (array_keys($u1['ach'] ?? []) as $k) if (strpos($k, 'drill') === 0) unset($u1['ach'][$k]);
    foreach (array_keys($u1['stats'] ?? []) as $k) if (strpos($k, 'drill') === 0) unset($u1['stats'][$k]);
  }
  unset($u1); $d0['dep'] = DEP;
  ftruncate($h, 0); rewind($h); fwrite($h, json_encode($d0, JSON_UNESCAPED_UNICODE)); fflush($h);
}
flock($h, LOCK_UN); unset($d0);

if ($a === 'user') {
  flock($h, LOCK_SH); $d = load($h); flock($h, LOCK_UN); fclose($h); khAug($d); // Kräuterhöhle-Kapitel auch im Profil zeigen
  $id = (string) ($_GET['u'] ?? '');
  if (!isset($d['users'][$id])) fail('nouser', 404);
  out(['user' => full($d['users'][$id], $id)]);
}

if ($a === 'gstat') {
  // Detail-Werte eines Spielers für ein Spiel (zum Vergleichen in der Bestenliste)
  flock($h, LOCK_SH); $d = load($h); flock($h, LOCK_UN); fclose($h); khAug($d);
  $id = (string) ($_GET['u'] ?? ''); $g = (string) ($_GET['g'] ?? '');
  if (!isset($d['users'][$id]) || !isset($GAMES[$g])) fail('nouser', 404);
  $u = $d['users'][$id]; $b = $u['best'][$g] ?? null; $x = $u['gs'][$g] ?? null; $j = $x ? json_decode($x['d'], true) : null; $st = [];
  $num = fn($v) => is_numeric($v) ? $v + 0 : 0; $sum = fn($a) => is_array($a) ? array_sum(array_map(fn($v) => is_numeric($v) ? $v + 0 : 0, $a)) : 0;
  if ($b && $g === 'mm') { $st[] = ['Stufe', $b['m']['l']]; $b = null; if (is_array($j)) { $st[] = ['Verdient gesamt', (float) ($j['total'] ?? 0)]; $st[] = ['Pads', (int) ($j['pads'] ?? 0)]; } $j = null; }
  if ($b && $g === 'kh') { $st[] = ['Kapitel', $b['m']['ch']]; $st[] = ['Helden', $b['m']['h']]; $b = null;
    if (is_array($j)) $st[] = ['Kämpfe', (int) array_sum(array_map(fn($v) => is_numeric($v) ? $v + 0 : 0, is_array($j['tries'] ?? null) ? $j['tries'] : []))];
    $j = null; }
  if ($b) $st[] = ['Bestwert', $b['s']];
  if (is_array($j)) {
    if ($g === 'drill') {
      $best = max(1, (int) $num($j['best'] ?? 1));
      $st[] = ['Universum', (int) floor(($best - 1) / 10) + 1];
      $st[] = ['Aktueller Planet', (int) $num($j['p'] ?? 1)];
      $pt = (int) $num($j['play'] ?? 0); $st[] = ['Spielzeit', $pt >= 3600 ? number_format($pt / 3600, 1, ',', '.') . ' Std.' : (int) floor($pt / 60) . ' Min.'];
      $st[] = ['Warps', (int) $num($j['pc'] ?? 0)];
      $st[] = ['Dunkle Materie gesamt', (int) $num($j['dmAll'] ?? 0)];
      $st[] = ['Waffen', is_array($j['w'] ?? null) ? count($j['w']) : 0];
      $st[] = ['Waffen-Stufen', (int) $sum($j['w'] ?? [])];
      $st[] = ['Skill-Stufen', (int) $sum($j['sk'] ?? [])];
      $st[] = ['Fähigkeiten', is_array($j['ab'] ?? null) ? count($j['ab']) : 0];
      $st[] = ['Teile im Hangar', is_array($j['inv'] ?? null) ? count($j['inv']) : 0];
      $st[] = ['Multiplikator', 'x' . number_format((float) ($j['wm'] ?? 1), 2)];
      $st[] = ['Kristalle', (int) $num($j['cry'] ?? 0)];
    } else {
      foreach ($j as $k => $v) {
        if (count($st) >= 12 || in_array($k, ['t', 'v', 'seed', 'own', 'last'], true)) continue;
        if (is_numeric($v)) $st[] = [(string) $k, $v + 0]; elseif (is_array($v)) $st[] = [(string) $k . '#', count($v)];
      }
    }
  }
  $ship = null;
  if ($g === 'drill' && is_array($j)) { $ship = ['eq' => $j['eq'] ?? null, 'lv' => is_array($j['lv'] ?? null) ? $j['lv'] : (object) [], 'w' => is_array($j['w'] ?? null) ? $j['w'] : (object) [], 'mod' => is_array($j['mod'] ?? null) ? $j['mod'] : (object) [], 'ab' => is_array($j['ab'] ?? null) ? $j['ab'] : (object) []]; }
  out(['stats' => $st, 'ls' => max((int) ($x['t'] ?? 0), (int) ($b['t'] ?? 0)), 'name' => $u['name'], 'ship' => $ship]);
}

if ($a === 'overall') {
  // Gesamt-Rangliste über alle Spiele: Punkte nach Platzierung (wie Formel 1)
  flock($h, LOCK_SH); $d = load($h); flock($h, LOCK_UN); fclose($h);
  khAug($d);
  $PTS = [25, 18, 15, 12, 10, 8, 6, 4, 2]; $pts = []; $ng = [];
  $OFF = ['krieg', 'match', 'quiz', 'duell', 'hof']; // archivierte Spiele zählen nicht mehr
  foreach ($GAMES as $g => $G) {
    if (in_array($g, $OFF, true)) continue;
    $rows = [];
    foreach ($d['users'] as $id => $u) { $b = $u['best'][$g] ?? null; if ($b) $rows[] = [$id, $b['s'], $b['t'] ?? 0]; }
    usort($rows, fn($x, $y) => $G['asc'] ? ($x[1] <=> $y[1] ?: $x[2] <=> $y[2]) : ($y[1] <=> $x[1] ?: $x[2] <=> $y[2]));
    foreach ($rows as $i => $r) { $pts[$r[0]] = ($pts[$r[0]] ?? 0) + ($PTS[$i] ?? 1); $ng[$r[0]] = ($ng[$r[0]] ?? 0) + 1; }
  }
  $list = [];
  foreach ($pts as $id => $pt) { $u = $d['users'][$id]; $ls = 0; foreach (($u['gs'] ?? []) as $x) $ls = max($ls, (int) ($x['t'] ?? 0)); foreach (($u['best'] ?? []) as $x) $ls = max($ls, (int) ($x['t'] ?? 0));
    $list[] = ['id' => $id, 'name' => $u['name'], 'av' => avOk($u['av']), 'img' => $u['img'] ?? 0, 'rh' => rh($u), 's' => $pt, 'nach' => count($u['ach'] ?? []), 'ng' => $ng[$id], 'ls' => $ls]; }
  usort($list, fn($x, $y) => $y['s'] <=> $x['s'] ?: $y['nach'] <=> $x['nach']);
  $me = $_GET['u'] ?? ''; $mine = null;
  foreach ($list as $i => &$r) { $r['you'] = $r['id'] === $me; if ($r['you']) $mine = ['rank' => $i + 1, 's' => $r['s']]; } unset($r);
  out(['list' => array_slice($list, 0, 300), 'n' => count($list), 'me' => $mine]);
}

if ($a === 'top') {
  flock($h, LOCK_SH); $d = load($h); flock($h, LOCK_UN); fclose($h); khAug($d);
  $g = $_GET['g'] ?? '';
  if (!isset($GAMES[$g])) fail('game');
  $asc = $GAMES[$g]['asc']; $rows = [];
  foreach ($d['users'] as $id => $u) {
    $b = $u['best'][$g] ?? null; if (!$b) continue;
    $m = $b['m'] ?? null;
    if ($g === 'drill' && isset($u['gs']['drill']['d'])) { $j = json_decode($u['gs']['drill']['d'], true); if (is_array($j) && isset($j['play']) && is_numeric($j['play'])) { if (!is_array($m)) $m = []; $m['pt'] = (int) $j['play']; } }
    $rows[] = ['id' => $id, 'name' => $u['name'], 'av' => avOk($u['av']), 'img' => $u['img'] ?? 0, 'rh' => rh($u), 's' => $b['s'], 'm' => $m, 't' => $b['t'] ?? 0, 'ls' => max((int) ($u['gs'][$g]['t'] ?? 0), (int) ($b['t'] ?? 0))];
  }
  usort($rows, fn($x, $y) => $asc ? ($x['s'] <=> $y['s'] ?: $x['t'] <=> $y['t']) : ($y['s'] <=> $x['s'] ?: $x['t'] <=> $y['t']));
  $me = $_GET['u'] ?? ''; $mine = null;
  foreach ($rows as $i => $r) if ($r['id'] === $me) $mine = ['rank' => $i + 1, 's' => $r['s']];
  $list = array_map(function ($r) use ($me) { $r['you'] = $r['id'] === $me; unset($r['t']); return $r; }, array_slice($rows, 0, 300));
  out(['list' => $list, 'n' => count($rows), 'me' => $mine]);
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST') { fclose($h); fail('method', 405); }
$in = json_decode(file_get_contents('php://input', false, null, 0, 300000), true);
if (!is_array($in)) { fclose($h); fail('json'); }

flock($h, LOCK_EX);
$d = load($h);
$finish = function ($res) use ($h, &$d) { ftruncate($h, 0); rewind($h); fwrite($h, json_encode($d, JSON_UNESCAPED_UNICODE)); fflush($h); flock($h, LOCK_UN); fclose($h); out($res); };
$stop = function ($e, $code = 400) use ($h) { flock($h, LOCK_UN); fclose($h); fail($e, $code); };

// Bremse gegen Passwort-Raten: max. 15 Fehlversuche pro IP in 10 Minuten
$ip = substr(hash('sha256', $_SERVER['REMOTE_ADDR'] ?? ''), 0, 16);
$d['rl'] = array_filter($d['rl'] ?? [], fn($x) => $x['t'] > time() - 600);
$rl = &$d['rl'];

function newToken(&$u) { $t = bin2hex(random_bytes(24)); $u['tok'] = array_slice(array_merge([hash('sha256', $t)], $u['tok'] ?? []), 0, 10); return $t; }
function userByLogin($d, $user) { $l = mb_strtolower($user); foreach ($d['users'] as $id => $u) if ($u['ul'] === $l) return $id; return null; }

if ($a === 'register') {
  $user = clean($in['user'] ?? '', 16); $pass = (string) ($in['pass'] ?? '');
  if (!preg_match('/^[\p{L}\p{N}_.\- ]{2,16}$/u', $user)) $stop('user');
  if (mb_strlen($pass) < 4 || strlen($pass) > 100) $stop('pass');
  if (count($d['users']) >= 3000) $stop('full', 503);
  if (nameTaken($d, $user, null)) $stop('taken', 409);
  $id = bin2hex(random_bytes(6));
  $u = ['user' => $user, 'ul' => mb_strtolower($user), 'ph' => password_hash($pass, PASSWORD_DEFAULT), 'name' => $user,
    'av' => in_array($in['av'] ?? '', $AV, true) ? $in['av'] : 'artur', 'img' => 0, 'best' => [], 'ach' => ['profil' => time()], 'stats' => [], 't' => time()];
  $tok = newToken($u); $d['users'][$id] = $u;
  $finish(['token' => $tok, 'me' => pub($u, $id)]);
}
if ($a === 'login') {
  $n = 0; foreach ($rl as $x) if ($x['ip'] === $ip) $n++;
  if ($n >= 15) $stop('slow', 429);
  $id = userByLogin($d, clean($in['user'] ?? '', 16));
  if (!$id || !password_verify((string) ($in['pass'] ?? ''), $d['users'][$id]['ph'])) { $rl[] = ['ip' => $ip, 't' => time()]; $finish(['e' => 'wrong']); }
  $tok = newToken($d['users'][$id]);
  $finish(['token' => $tok, 'me' => pub($d['users'][$id], $id)]);
}

// Geheim-Codes: schalten Test-Spiele frei. Mit Konto wird die Freischaltung im Profil gespeichert (nur für dieses Konto).
// Der Code selbst steht nur als Hash hier drin.
$SECRET = [
  hash('sha256', 'bbcode:420') => ['g' => 'kh', 'name' => 'Die Legenden der Kräuterhöhle', 'v' => '0.5', 'url' => 'kraeuterhoehle/'],
  hash('sha256', 'bbcode:421') => ['g' => 'ernte', 'name' => 'Erntezeit', 'v' => '1.0', 'url' => 'ernte/'],
  hash('sha256', 'bbcode:7878') => ['g' => 'hl', 'name' => 'Höhlenlauf', 'v' => '0.1', 'url' => 'hoehlenlauf/'],
  hash('sha256', 'bbcode:0811') => ['g' => 'ks', 'name' => 'Kräuterschenke', 'v' => '2.6', 'url' => 'schenke/'],
  hash('sha256', 'bbcode:422') => ['g' => 'hw', 'name' => 'Höhlenwacht', 'v' => '1.7', 'url' => 'wacht/'],
  hash('sha256', 'bbcode:424') => ['g' => 'hw', 'name' => 'Höhlenwacht', 'v' => '1.7', 'url' => 'wacht/'],
  hash('sha256', 'bbcode:423') => ['g' => 'kt', 'name' => 'Kräuter-Titanen', 'v' => '0.3', 'url' => 'titanen/'],
  hash('sha256', 'bbcode:222') => ['g' => 'kk', 'name' => 'Kräuter-Kapitalist', 'v' => '0.8', 'url' => 'kapital/'],
  hash('sha256', 'bbcode:666') => ['g' => 'kl', 'name' => 'Station 666', 'v' => '0.6', 'url' => 'klinik/'],
  hash('sha256', 'bbcode:0000') => ['g' => 'zk', 'name' => 'Zeitenkrieg', 'v' => '0.4', 'url' => 'zeit/'],
  hash('sha256', 'bbcode:187') => ['g' => 'sl', 'name' => 'Bubatz-Schleuder', 'v' => '0.5', 'url' => 'schleuder/'],
  hash('sha256', 'bbcode:777') => ['g' => 'bt', 'name' => 'Bubatz-Beet', 'v' => '0.1', 'url' => 'beet/'],
  hash('sha256', 'bbcode:555') => ['g' => 'fb', 'name' => 'Bubatz-Fabrik', 'v' => '0.7', 'url' => 'fabrik/'],
  hash('sha256', 'bbcode:7777') => ['g' => 'kg', 'name' => 'Kugel-Kracher', 'v' => '0.3', 'url' => 'kugel/'],
  hash('sha256', 'bbcode:1111') => ['g' => 'st', 'name' => 'Spieleschmiede', 'v' => '0.2', 'url' => 'studio/'],
  hash('sha256', 'bbcode:78052') => ['g' => 'bw', 'name' => 'Bubatz-Bollwerk', 'v' => '0.5', 'url' => 'bollwerk/'],
  hash('sha256', 'bbcode:1859') => ['g' => 'ol', 'name' => 'Ölrausch', 'v' => '0.2', 'url' => 'oel/'],
  hash('sha256', 'bbcode:1337') => ['g' => 'wk', 'name' => 'Bandenwerk', 'v' => '0.1', 'url' => 'werk/'],
  hash('sha256', 'bbcode:2412') => ['g' => 'sm', 'name' => 'Bubatz-Sturm', 'v' => '0.3', 'url' => 'sturm/'],
  hash('sha256', 'bbcode:1312') => ['g' => 'kz', 'name' => 'Kerkerzeit', 'v' => '0.8', 'url' => 'kerker/'],
  hash('sha256', 'bbcode:747') => ['g' => 'uf', 'name' => 'Überflieger', 'v' => '0.3.4', 'url' => 'flug/'],
  hash('sha256', 'bbcode:3333') => ['g' => 'kr', 'name' => 'Königsgold', 'v' => '4.2', 'url' => 'thron/'],
  '09112f6427489623c26aeaf8ca49510134d6c47ad951c31d866d3ca5c54e1158' => ['g' => 'sf', 'name' => 'Sonnfurt', 'v' => '0.4', 'url' => 'sonnfurt/'],
  'ad956bc5b90eac8bec5e69860be2345174b133c041fc46bdfe50f32ee1960bb3' => ['g' => 'wb', 'name' => 'Weltbande', 'v' => '0.5', 'url' => 'weltbande/'],
];
// Marios eigene Beta-Spiele (site/m-*): Codes erzeugt die Mario-Schleuse, Ronans Codes gehen vor
if (is_file(__DIR__ . '/mario_codes.php')) { $mc = @include __DIR__ . '/mario_codes.php'; if (is_array($mc)) $SECRET += $mc; }
if ($a === 'code') {
  $n = 0; foreach ($rl as $x) if ($x['ip'] === $ip) $n++;
  if ($n >= 15) $stop('slow', 429);
  $c = preg_replace('/\s+/', '', (string) ($in['code'] ?? ''));
  $G = $SECRET[hash('sha256', 'bbcode:' . $c)] ?? null;
  if (!$G) { $rl[] = ['ip' => $ip, 't' => time()]; $finish(['e' => 'wrong']); }
  $cid = (string) ($in['id'] ?? ''); $ctok = (string) ($in['token'] ?? '');
  $cu = $d['users'][$cid] ?? null;
  if ($cu && in_array(hash('sha256', $ctok), $cu['tok'] ?? [], true)) {
    if (!isset($d['users'][$cid]['unl'][$G['g']])) $d['users'][$cid]['unl'][$G['g']] = time();
    $finish(['game' => $G, 'me' => pub($d['users'][$cid], $cid)]);
  }
  $finish(['game' => $G]);
}

// Ab hier: angemeldet
$id = (string) ($in['id'] ?? ''); $tok = (string) ($in['token'] ?? '');
$u = $d['users'][$id] ?? null;
if (!$u || !in_array(hash('sha256', $tok), $u['tok'] ?? [], true)) $stop('auth', 401);
$U = &$d['users'][$id];

if ($a === 'logout') { $U['tok'] = array_values(array_filter($U['tok'], fn($x) => $x !== hash('sha256', $tok))); $finish(['ok' => 1]); }
if ($a === 'me') $finish(['me' => pub($U, $id)]);

// Freunde
$rm = function (&$arr, $x) { $arr = array_values(array_diff($arr ?? [], [$x])); };
$befriend = function ($a1, $b1) use (&$d, $rm) {
  foreach ([[$a1, $b1], [$b1, $a1]] as [$x, $y]) {
    $X = &$d['users'][$x];
    $X['fr'] = array_values(array_unique(array_merge($X['fr'] ?? [], [$y])));
    $rm($X['req'], $y); $rm($X['sent'], $y);
    unset($X);
  }
};
if ($a === 'friend') {
  $to = mb_strtolower(clean($in['to'] ?? '', 16)); $tid = null;
  foreach ($d['users'] as $k => $x) if ($x['ul'] === $to || mb_strtolower($x['name']) === $to) { $tid = $k; break; }
  if (!$tid) $stop('nouser', 404);
  if ($tid === $id) $stop('self');
  if (in_array($tid, $U['fr'] ?? [], true)) $stop('already');
  if (count($U['fr'] ?? []) >= 200) $stop('full');
  if (in_array($tid, $U['req'] ?? [], true)) { $befriend($id, $tid); $finish(['ok' => 1, 'now' => 'friends', 'me' => pub($d['users'][$id], $id)]); }
  $T = &$d['users'][$tid];
  $T['req'] = array_values(array_unique(array_merge($T['req'] ?? [], [$id])));
  unset($T);
  $U['sent'] = array_values(array_unique(array_merge($U['sent'] ?? [], [$tid])));
  $finish(['ok' => 1, 'now' => 'sent', 'name' => $d['users'][$tid]['name'], 'me' => pub($U, $id)]);
}
if ($a === 'accept' || $a === 'decline' || $a === 'unfriend') {
  $o = (string) ($in['u'] ?? ''); if (!isset($d['users'][$o])) $stop('nouser', 404);
  if ($a === 'accept') { if (!in_array($o, $U['req'] ?? [], true)) $stop('noreq'); $befriend($id, $o); }
  else {
    $O = &$d['users'][$o];
    $rm($U['req'], $o); $rm($U['sent'], $o); $rm($U['fr'], $o);
    $rm($O['req'], $id); $rm($O['sent'], $id); $rm($O['fr'], $id);
    unset($O);
  }
  $finish(['ok' => 1, 'me' => pub($d['users'][$id], $id)]);
}
if ($a === 'friends') {
  $map = fn($ids) => array_values(array_filter(array_map(fn($x) => isset($d['users'][$x]) ? lite($d['users'][$x], $x) : null, $ids ?? [])));
  $finish(['fr' => $map($U['fr'] ?? []), 'req' => $map($U['req'] ?? []), 'sent' => $map($U['sent'] ?? []), 'me' => pub($U, $id)]);
}

// Spiel-Einladungen (nur an Freunde)
if ($a === 'invite') {
  $to = (string) ($in['to'] ?? ''); $g = (string) ($in['g'] ?? ''); $c = (string) ($in['c'] ?? '');
  if (!in_array($to, $U['fr'] ?? [], true) || !isset($d['users'][$to])) $stop('notfriend', 403);
  if (!in_array($g, ['quiz', 'schach'], true) || !preg_match('/^[A-Za-z0-9]{4}$/', $c)) $stop('bad');
  $T = &$d['users'][$to];
  $T['inv'] = array_values(array_filter($T['inv'] ?? [], fn($x) => $x['t'] > time() - 7200 && !($x['from'] === $id && $x['g'] === $g)));
  $T['inv'][] = ['id' => bin2hex(random_bytes(4)), 'from' => $id, 'g' => $g, 'c' => $c, 't' => time()];
  $T['inv'] = array_slice($T['inv'], -20);
  unset($T);
  $finish(['ok' => 1]);
}
if ($a === 'inbox') {
  $U['inv'] = array_values(array_filter($U['inv'] ?? [], fn($x) => $x['t'] > time() - 7200 && isset($d['users'][$x['from']])));
  $inv = array_map(fn($x) => ['id' => $x['id'], 'g' => $x['g'], 'c' => $x['c'], 't' => $x['t'], 'from' => lite($d['users'][$x['from']], $x['from'])], $U['inv']);
  $finish(['inv' => $inv, 'me' => pub($U, $id)]);
}
if ($a === 'inv_done') {
  $iid = (string) ($in['iid'] ?? '');
  $U['inv'] = array_values(array_filter($U['inv'] ?? [], fn($x) => $x['id'] !== $iid));
  $finish(['ok' => 1]);
}

// Spielstände in der Cloud (z. B. Bandenhof)
if ($a === 'gput') {
  $g = (string) ($in['g'] ?? ''); $data = (string) ($in['data'] ?? '');
  $mg = preg_match('/^m-[a-z0-9-]{2,17}$/', $g) && is_dir(__DIR__ . "/../$g"); // Marios Spiele dürfen auch im Konto speichern
  if ((!$mg && !in_array($g, ['hof', 'meta', 'runner', 'krieg', 'match', 'drill', 'ks', 'kh', 'hw', 'kt', 'mm', 'kk', 'sl', 'bt', 'fb', 'st', 'bw', 'ol', 'wk', 'kr', 'sm', 'uf', 'kz'], true)) || strlen($data) > 60000) $stop('bad');
  $U['gs'][$g] = ['d' => $data, 't' => time()];
  $finish(['ok' => 1]);
}
if ($a === 'mput') {
  if (!is_array($in['m'] ?? null)) $stop('bad');
  $U['meta'] = mergeM(metaOf($U), $in['m'], !empty($in['own']));
  $finish(['meta' => $U['meta']]);
}
if ($a === 'gget') {
  $g = (string) ($in['g'] ?? '');
  $x = $U['gs'][$g] ?? null;
  $finish(['data' => $x ? $x['d'] : null, 't' => $x ? $x['t'] : 0]);
}

if ($a === 'save') {
  // Profil
  if (isset($in['name'])) {
    $name = clean($in['name'], 16);
    if ($name === '' ) $stop('name');
    if (nameTaken($d, $name, $id)) $stop('taken', 409);
    $U['name'] = $name;
  }
  if (isset($in['av']) && in_array($in['av'], $AV, true)) { $U['av'] = $in['av']; }
  if (isset($in['img'])) {
    if ($in['img'] === null || $in['img'] === '') { $U['img'] = 0; @unlink("$dir/img/$id.jpg"); }
    elseif (preg_match('#^data:image/jpeg;base64,([A-Za-z0-9+/=]+)$#', $in['img'], $m)) {
      $bin = base64_decode($m[1]);
      if (!$bin || strlen($bin) > 120000 || substr($bin, 0, 3) !== "\xFF\xD8\xFF") $stop('img');
      file_put_contents("$dir/img/$id.jpg", $bin); $U['img'] = time();
    } else $stop('img');
  }
  if (isset($in['pass'])) {
    if (!password_verify((string) ($in['old'] ?? ''), $U['ph'])) $stop('wrong', 403);
    if (mb_strlen((string) $in['pass']) < 4) $stop('pass');
    $U['ph'] = password_hash((string) $in['pass'], PASSWORD_DEFAULT);
  }
  // Alte Seiten (vor dem Neustart) dürfen keine alten Bestwerte/Erfolge zurückschreiben
  $epOk = (int) ($in['ep'] ?? 0) >= EP;
  if (!$epOk) { unset($in['best'], $in['ach'], $in['stats']); }
  if ((int) ($in['dep'] ?? 0) < DEP) { unset($in['best']['drill']); foreach (['ach', 'stats'] as $kk) if (isset($in[$kk]) && is_array($in[$kk])) foreach (array_keys($in[$kk]) as $k) if (strpos((string) $k, 'drill') === 0) unset($in[$kk][$k]); }
  // Bestwerte: nur bessere übernehmen
  foreach (($in['best'] ?? []) as $g => $b) {
    if (!isset($GAMES[$g]) || !is_array($b)) continue;
    $G = $GAMES[$g]; $s = round((float) ($b['s'] ?? 0), 1);
    if (!is_finite($s) || $s < $G['min'] || $s > $G['max']) continue;
    $old = $U['best'][$g] ?? null;
    if (!$old || ($G['asc'] ? $s < $old['s'] : $s > $old['s'])) $U['best'][$g] = ['s' => $s, 'm' => cleanMeta($b['m'] ?? null), 't' => time()];
  }
  foreach (($in['ach'] ?? []) as $k => $t) if (in_array($k, $ACH, true) && !isset($U['ach'][$k])) $U['ach'][$k] = time();
  if (array_key_exists('rh', $in)) { if ($in['rh'] === '' || $in['rh'] === null) $U['rh'] = ''; elseif (rhOk($U, $in['rh'])) $U['rh'] = $in['rh']; }
  foreach (($in['stats'] ?? []) as $k => $v) {
    $k = substr(preg_replace('/[^a-z0-9_]/i', '', (string) $k), 0, 24);
    if ($k !== '' && is_numeric($v) && count($U['stats']) < 100) $U['stats'][$k] = max($U['stats'][$k] ?? 0, min(1e7, (int) $v));
  }
  $finish(['me' => pub($U, $id)]);
}
$stop('action');
