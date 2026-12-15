<?php
/** Shared helpers for the website form handlers. Not reachable directly from the web (see .htaccess). */
declare(strict_types=1);

if (!defined('FMC_API')) { http_response_code(403); exit; }

$FMC = require __DIR__ . '/config.php';
date_default_timezone_set('Africa/Nairobi');

function fmc_json(int $status, array $body): void {
    http_response_code($status);
    header('Content-Type: application/json; charset=utf-8');
    header('X-Content-Type-Options: nosniff');
    header('Cache-Control: no-store');
    echo json_encode($body, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    exit;
}

function fmc_require_post(): void {
    if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
        header('Allow: POST');
        fmc_json(405, ['ok' => false, 'error' => 'Method not allowed.']);
    }
    // Honeypot: real visitors never fill the hidden "website" field.
    if (!empty($_POST['website'])) {
        fmc_json(200, ['ok' => true]);
    }
}

/** Plain-text field: trimmed, control characters removed, length-limited. */
function fmc_field(string $name, int $max = 200, bool $required = true): string {
    $v = isset($_POST[$name]) && is_string($_POST[$name]) ? $_POST[$name] : '';
    $v = mb_scrub($v, 'UTF-8');   // replace malformed byte sequences instead of rejecting the value
    $v = trim(preg_replace('/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/u', '', $v) ?? '');
    if (mb_strlen($v) > $max) { $v = mb_substr($v, 0, $max); }
    if ($required && $v === '') {
        fmc_json(422, ['ok' => false, 'error' => 'Please complete all required fields.', 'field' => $name]);
    }
    return $v;
}

function fmc_email(string $name = 'email'): string {
    $v = fmc_field($name, 254);
    if (!filter_var($v, FILTER_VALIDATE_EMAIL)) {
        fmc_json(422, ['ok' => false, 'error' => 'Please enter a valid email address.', 'field' => $name]);
    }
    return $v;
}

function fmc_phone(string $name = 'phone', bool $required = true): string {
    $v = fmc_field($name, 40, $required);
    if ($v !== '' && !preg_match('/^[0-9+()\-\s]{7,40}$/', $v)) {
        fmc_json(422, ['ok' => false, 'error' => 'Please enter a valid phone number.', 'field' => $name]);
    }
    return $v;
}

function fmc_storage(string $sub = ''): string {
    global $FMC;
    $dir = rtrim($FMC['storage_dir'], '/\\') . ($sub !== '' ? DIRECTORY_SEPARATOR . $sub : '');
    if (!is_dir($dir) && !@mkdir($dir, 0750, true) && !is_dir($dir)) {
        fmc_json(500, ['ok' => false, 'error' => 'The server could not save your submission. Please email us instead.']);
    }
    return $dir;
}

/** Simple per-IP, per-form hourly limit stored in the private folder. */
function fmc_rate_limit(string $form): void {
    global $FMC;
    $ip = $_SERVER['REMOTE_ADDR'] ?? 'unknown';
    $file = fmc_storage('ratelimit') . DIRECTORY_SEPARATOR . $form . '-' . hash('sha256', $ip) . '.json';
    $now = time();
    $hits = is_file($file) ? (json_decode((string)file_get_contents($file), true) ?: []) : [];
    $hits = array_values(array_filter($hits, fn($t) => is_int($t) && $t > $now - 3600));
    if (count($hits) >= (int)$FMC['rate_limit_per_hour']) {
        fmc_json(429, ['ok' => false, 'error' => 'Too many submissions. Please try again later or email us.']);
    }
    $hits[] = $now;
    file_put_contents($file, json_encode($hits), LOCK_EX);
}

/** Append a row to a CSV log in the private folder (values are neutralised against spreadsheet formula injection). */
function fmc_log(string $name, array $row): void {
    $file = fmc_storage() . DIRECTORY_SEPARATOR . $name . '.csv';
    $new = !is_file($file);
    $fh = fopen($file, 'ab');
    if (!$fh) { return; }
    flock($fh, LOCK_EX);
    if ($new) { fputcsv($fh, array_keys($row)); }
    fputcsv($fh, array_map(fn($v) => preg_match('/^[=+\-@\t\r]/', (string)$v) ? "'" . $v : (string)$v, array_values($row)));
    flock($fh, LOCK_UN);
    fclose($fh);
}

/** Validates an uploaded CV by size, extension and file signature; returns [tmp path, safe original name, ext]. */
function fmc_cv(string $field = 'cv'): array {
    global $FMC;
    $f = $_FILES[$field] ?? null;
    if (!$f || !is_array($f) || ($f['error'] ?? UPLOAD_ERR_NO_FILE) === UPLOAD_ERR_NO_FILE) {
        fmc_json(422, ['ok' => false, 'error' => 'Please attach your CV.', 'field' => $field]);
    }
    if ($f['error'] === UPLOAD_ERR_INI_SIZE || $f['error'] === UPLOAD_ERR_FORM_SIZE || $f['size'] > $FMC['max_cv_bytes']) {
        fmc_json(422, ['ok' => false, 'error' => 'Your CV is too large. The maximum size is 5 MB.', 'field' => $field]);
    }
    if ($f['error'] !== UPLOAD_ERR_OK || !is_uploaded_file($f['tmp_name'])) {
        fmc_json(422, ['ok' => false, 'error' => 'The upload failed. Please try again.', 'field' => $field]);
    }
    $ext = strtolower(pathinfo((string)$f['name'], PATHINFO_EXTENSION));
    if (!in_array($ext, $FMC['allowed_cv'], true)) {
        fmc_json(422, ['ok' => false, 'error' => 'Please upload your CV as a PDF, DOC or DOCX file.', 'field' => $field]);
    }
    $head = (string)file_get_contents($f['tmp_name'], false, null, 0, 8);
    $ok = ($ext === 'pdf' && str_starts_with($head, '%PDF'))
       || ($ext === 'doc' && str_starts_with($head, "\xD0\xCF\x11\xE0\xA1\xB1\x1A\xE1"))
       || ($ext === 'docx' && str_starts_with($head, "PK\x03\x04"));
    if (!$ok) {
        fmc_json(422, ['ok' => false, 'error' => 'That file does not look like a valid PDF, DOC or DOCX document.', 'field' => $field]);
    }
    $base = preg_replace('/[^A-Za-z0-9._-]+/', '-', pathinfo((string)$f['name'], PATHINFO_FILENAME)) ?: 'cv';
    return [$f['tmp_name'], substr($base, 0, 60) . '.' . $ext, $ext];
}

/** Sends a plain-text email, optionally with one attachment. Returns true on success. */
function fmc_mail(string $subject, string $body, string $replyTo = '', ?string $attachPath = null, string $attachName = ''): bool {
    global $FMC;
    $clean = fn($s) => trim(str_replace(["\r", "\n"], ' ', $s));
    $from = sprintf('%s <%s>', $clean($FMC['from_name']), $clean($FMC['from_email']));
    $headers = ['From: ' . $from, 'MIME-Version: 1.0'];
    if ($replyTo !== '' && filter_var($replyTo, FILTER_VALIDATE_EMAIL)) { $headers[] = 'Reply-To: ' . $clean($replyTo); }
    $subject = '=?UTF-8?B?' . base64_encode($clean($subject)) . '?=';
    if ($attachPath === null) {
        $headers[] = 'Content-Type: text/plain; charset=UTF-8';
        $headers[] = 'Content-Transfer-Encoding: 8bit';
        $message = $body;
    } else {
        $boundary = 'fmc_' . bin2hex(random_bytes(12));
        $headers[] = 'Content-Type: multipart/mixed; boundary="' . $boundary . '"';
        $mime = ['pdf' => 'application/pdf', 'doc' => 'application/msword',
                 'docx' => 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'][strtolower(pathinfo($attachName, PATHINFO_EXTENSION))] ?? 'application/octet-stream';
        $message = "--$boundary\r\nContent-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: 8bit\r\n\r\n$body\r\n"
                 . "--$boundary\r\nContent-Type: $mime; name=\"$attachName\"\r\nContent-Transfer-Encoding: base64\r\n"
                 . "Content-Disposition: attachment; filename=\"$attachName\"\r\n\r\n"
                 . chunk_split(base64_encode((string)file_get_contents($attachPath))) . "--$boundary--";
    }
    return @mail($FMC['recipient'], $subject, $message, implode("\r\n", $headers));
}
