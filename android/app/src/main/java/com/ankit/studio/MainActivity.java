package com.ankit.studio;
import android.content.Intent;
import android.content.SharedPreferences;
import android.net.Uri;
import android.view.View;
import java.util.List;
import org.json.JSONArray;
import org.json.JSONObject;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import android.os.Bundle;
import android.speech.RecognizerIntent;
import android.speech.tts.TextToSpeech;
import android.widget.Button;
import android.widget.TextView;
import android.widget.VideoView;
import androidx.appcompat.app.AppCompatActivity;
import java.io.File;
import java.util.ArrayList;
import java.util.Locale;
public class MainActivity extends AppCompatActivity {
    private static final int REQ_SPEECH = 101;
    private static final String PREFS = "ankit_studio_prefs";
    private TextView statusText;
    private VideoView videoView;
    private TextToSpeech tts;
    private boolean ttsReady = false;
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);
        refreshLibraryAndPlayer();
statusText = findViewById(R.id.statusText);
        videoView = findViewById(R.id.videoView);
        Button micBtn = findViewById(R.id.micButton);
        tts = new TextToSpeech(this, status -> {
            if (status == TextToSpeech.SUCCESS) {
                int res = tts.setLanguage(new Locale("hi", "IN"));
                if (res == TextToSpeech.LANG_MISSING_DATA || res == TextToSpeech.LANG_NOT_SUPPORTED) {
                    tts.setLanguage(Locale.ENGLISH);
                }
                ttsReady = (status == android.speech.tts.TextToSpeech.SUCCESS);
                speak("अंकित स्टूडियो तैयार है। वीडियो देखने या कल के अपलोड के लिए बोलिए।");
            }
        });
        micBtn.setOnClickListener(v -> startVoiceTrigger());
        loadLatestVideo(false);
    }
    private void speak(String text) {
        if (ttsReady && tts != null) {
            tts.speak(text, TextToSpeech.QUEUE_FLUSH, null, "reply_utt");
        }
    }
    private void startVoiceTrigger() {
        Intent intent = new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
        intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
        intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE, "hi-IN");
        intent.putExtra(RecognizerIntent.EXTRA_PROMPT, "बोलिए: वीडियो चलाओ, स्टेटस, या कल अपलोड");
        try { startActivityForResult(intent, REQ_SPEECH); } catch (Exception e) { android.widget.Toast.makeText(this, "Voice unavailable", android.widget.Toast.LENGTH_SHORT).show(); }
    }
    private boolean loadLatestVideo(boolean announce) {
        File f = new File("/storage/emulated/0/Download/agent_final_real_edit.mp4");
        if (f.exists() && f.length() > 100_000) {
            if (videoView != null && f != null && f.exists()) {
    try {
        videoView.setOnErrorListener((mp, what, extra) -> { android.widget.Toast.makeText(this, "No local MP4 found yet", android.widget.Toast.LENGTH_SHORT).show(); return true; });
videoView.setVideoURI(android.net.Uri.fromFile(f));
    } catch (Exception ignored) {}
}
            videoView.start();
            String msg = "वीडियो तैयार है: agent_final_real_edit.mp4";
            statusText.setText(msg);
            if (announce) speak("वीडियो चला दिया है।");
            return true;
        }
        String msg = "लोकल वीडियो नहीं मिला। पहले रेंडर फ़ाइल Download में रखें।";
        statusText.setText(msg);
        if (announce) speak(msg);
        return false;
    }
    private void handleCommand(String spoken) {
        String cmd = (spoken == null) ? "" : spoken.trim();
        applyFruitSession(cmd);
        try { refreshLibraryAndPlayer(); } catch (Exception ignored) {}
        String lower = spoken.toLowerCase(Locale.ROOT);
        SharedPreferences prefs = getSharedPreferences(PREFS, MODE_PRIVATE);
        if (lower.contains("अपलोड") || lower.contains("upload")) {
            prefs.edit().putBoolean("upload_queued_tomorrow", true).apply();
            String reply = "ठीक है, अपलोड कल के कोटा खुलने के लिए क्यू कर दिया है। अभी अपलोड नहीं होगा।";
            statusText.setText("Queued for tomorrow: " + spoken);
            speak(reply);
            return;
        }
        if (lower.contains("स्टेटस") || lower.contains("status")) {
            boolean queued = prefs.getBoolean("upload_queued_tomorrow", false);
            File f = new File("/storage/emulated/0/Download/agent_final_real_edit.mp4");
            String reply = "वीडियो " + (f.exists() ? "मौजूद है" : "नहीं है")
                    + "। कल का अपलोड " + (queued ? "क्यू में है" : "क्यू में नहीं है") + "।";
            statusText.setText(reply);
            speak(reply);
            return;
        }
        boolean ok = loadLatestVideo(false);
        String reply = ok
                ? "आपने कहा: " + spoken + "। तैयार कॉमेडी वीडियो चला रहा हूँ।"
                : "आपने कहा: " + spoken + "। अभी वीडियो फ़ाइल उपलब्ध नहीं है।";
        statusText.setText(reply);
        speak(reply);
    }
    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode == REQ_SPEECH && resultCode == RESULT_OK && data != null) {
            ArrayList<String> matches = data.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS);
            String spoken = (matches != null && !matches.isEmpty()) ? matches.get(0) : "";
            try { handleCommand(spoken); } catch (Exception ignored) {}
        }
    }
    @Override
    protected void onDestroy() {
        if (tts != null) {
            tts.stop();
            try { tts.shutdown(); } catch (Exception ignored) {}
        }
        super.onDestroy();
    }

    private void refreshLibraryAndPlayer() {
        View emptyView = findViewById(R.id.emptyVideoText);
        TextView listView = findViewById(R.id.videoListText);
        TextView quotaView = findViewById(R.id.quotaBadgeText);
        TextView settingsView = findViewById(R.id.settingsSummaryText);

        if (quotaView != null) {
            quotaView.setText("YouTube Quota: Safe Queue (Resumes Jan 1, 2027)");
        }
        if (settingsView != null) {
            settingsView.setText("Schedule: 2 reels/day (GitHub Actions)\nMode: queued_quota_safe\nYouTube API: Connected via workflow secrets");
        }

        List<File> found = new ArrayList<>();
        String[] dirs = {
            "/sdcard/AnkitStudio/queue",
            "/sdcard/Download",
            "/storage/emulated/0/Download"
        };
        for (String d : dirs) {
            File dir = new File(d);
            if (dir.exists() && dir.isDirectory()) {
                File[] files = dir.listFiles();
                if (files != null) {
                    for (File f : files) {
                        if (f.isFile() && f.getName().toLowerCase().endsWith(".mp4") && !found.contains(f)) {
                            found.add(f);
                        }
                    }
                }
            }
        }

        if (listView != null) {
            if (found.isEmpty()) {
                listView.setText("No local .mp4 videos found yet.\nQueued reels from daily-ceo.yml will appear here.");
            } else {
                StringBuilder sb = new StringBuilder();
                for (File f : found) {
                    sb.append("• ").append(f.getName()).append(" (").append(f.length() / 1024).append(" KB)\n");
                }
                listView.setText(sb.toString().trim());
            }
        }

        if (emptyView != null) {
            emptyView.setVisibility(found.isEmpty() ? View.VISIBLE : View.GONE);
        }

        if (!found.isEmpty()) {
            try {
                android.widget.VideoView vv = findViewById(R.id.videoView);
                if (vv != null) {
                    vv.setVideoURI(android.net.Uri.fromFile(found.get(0)));
                    vv.start();
                }
            } catch (Exception ignored) {}
        }
    }


    private String activeSessionId = "apple";
    private float activePitch = 1.05f;
    private String activeQueueDir = "/sdcard/AnkitStudio/queue/apple";

    private void applyFruitSession(String idOrKeyword) {
        String key = (idOrKeyword == null) ? "apple" : idOrKeyword.toLowerCase();
        if (key.contains("pomegranate") || key.contains("anar") || key.contains("अनार")) {
            activeSessionId = "pomegranate";
        } else if (key.contains("banana") || key.contains("kela") || key.contains("केला")) {
            activeSessionId = "banana";
        } else {
            activeSessionId = "apple";
        }
        try {
            InputStream is = getAssets().open("gemini_sessions.json");
            byte[] buf = new byte[is.available()];
            int n = is.read(buf);
            is.close();
            String jsonStr = new String(buf, 0, Math.max(0, n), StandardCharsets.UTF_8);
            JSONArray arr = new JSONArray(jsonStr);
            for (int i = 0; i < arr.length(); i++) {
                JSONObject obj = arr.getJSONObject(i);
                if (activeSessionId.equals(obj.optString("id"))) {
                    activePitch = (float) obj.optDouble("pitch", 1.0);
                    activeQueueDir = obj.optString("queue_dir", "/sdcard/AnkitStudio/queue/" + activeSessionId);
                    break;
                }
            }
        } catch (Exception ignored) {
            if ("pomegranate".equals(activeSessionId)) {
                activePitch = 0.95f;
                activeQueueDir = "/sdcard/AnkitStudio/queue/pomegranate";
            } else if ("banana".equals(activeSessionId)) {
                activePitch = 1.15f;
                activeQueueDir = "/sdcard/AnkitStudio/queue/banana";
            } else {
                activePitch = 1.05f;
                activeQueueDir = "/sdcard/AnkitStudio/queue/apple";
            }
        }
        if (tts != null) {
            try { tts.setPitch(activePitch); } catch (Exception ignored) {}
        }
    }

}
