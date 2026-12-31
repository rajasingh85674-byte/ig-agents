<?php
header('Content-Type: application/json; charset=utf-8');
$base = __DIR__;
$registryFile = $base . '/api_slots_registry.json';
$worldFile = $base . '/world_bible.json';
$planFile = $base . '/scene_plan.json';

$registry = file_exists($registryFile) ? json_decode(file_get_contents($registryFile), true) : [];
$world = file_exists($worldFile) ? json_decode(file_get_contents($worldFile), true) : [];
$plan = file_exists($planFile) ? json_decode(file_get_contents($planFile), true) : [];

echo json_encode([
    'status' => 'ok',
    'api_slots' => $registry,
    'characters_count' => isset($world['characters']) ? count($world['characters']) : 0,
    'shots_count' => isset($plan['shots']) ? count($plan['shots']) : 0,
    'final_edit_path' => getenv('HOME') . '/storage/downloads/agent_final_real_edit.mp4'
], JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE);
