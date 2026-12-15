<?php
/**
 * Danhier & Co. Consultants – form handler settings.
 * Edit these values on the live server. This file is not reachable from the web (see .htaccess).
 */
return [
    // Where applications, enquiries and subscriptions are emailed.
    'recipient'     => '[EMAIL]',
    // Sender address for notification emails. Use an address on your own domain so mail is not marked as spam.
    'from_email'    => 'no-reply@[DOMAIN]',
    'from_name'     => 'Danhier & Co. Website',

    // Private folder for saved CVs and submission logs. Keep it OUTSIDE the public web folder.
    // Default: a folder named "danhier-private" next to the website folder (e.g. next to public_html).
    'storage_dir'   => dirname(__DIR__, 2) . DIRECTORY_SEPARATOR . 'danhier-private',

    // CV uploads
    'max_cv_bytes'  => 5 * 1024 * 1024,           // 5 MB
    'allowed_cv'    => ['pdf', 'doc', 'docx'],

    // Basic abuse protection: maximum submissions per IP address per hour (per form).
    'rate_limit_per_hour' => 10,
];
