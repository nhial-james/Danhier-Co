<?php
/** Contact form enquiry: saved privately and emailed to the company. */
declare(strict_types=1);
define('FMC_API', true);
require __DIR__ . '/lib.php';

fmc_require_post();
fmc_rate_limit('contact');

$first   = fmc_field('First-Name', 80);
$last    = fmc_field('Last-Name', 80);
$email   = fmc_email('Email');
$phone   = fmc_phone('Phone', false);
$service = fmc_field('Service', 120, false);
$message = fmc_field('Message', 4000, false);
$org     = fmc_field('Organisation', 120, false);
$segment = fmc_field('Segment', 120, false);
$page    = fmc_field('Page', 200, false);

$body = "New enquiry from the website contact form.\n\n"
      . "Name:     $first $last\nOrg:      $org\nEmail:    $email\nPhone:    $phone\nSegment:  $segment\nTopic:    $service\nPage:     $page\n\nMessage:\n$message\n";
$mailed = fmc_mail('Website enquiry' . ($service !== '' ? " – $service" : '') . " – $first $last", $body, $email);

fmc_log('enquiries', ['received' => date('c'), 'name' => "$first $last", 'email' => $email, 'phone' => $phone,
    'organisation' => $org, 'segment' => $segment, 'topic' => $service, 'page' => $page, 'message' => $message, 'emailed' => $mailed ? 'yes' : 'no']);

fmc_json(200, ['ok' => true]);
