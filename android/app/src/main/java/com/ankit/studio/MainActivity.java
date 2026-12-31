package com.ankit.studio;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.speech.RecognizerIntent;
import android.widget.Button;
import android.widget.TextView;
import android.widget.VideoView;
import androidx.appcompat.app.AppCompatActivity;
import java.io.File;
import java.util.ArrayList;
public class MainActivity extends AppCompatActivity {
    private static final int REQ_SPEECH = 101;
    private TextView statusText;
    private VideoView videoView;
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);
        statusText = findViewById(R.id.statusText);
        videoView = findViewById(R.id.videoView);
        Button micBtn = findViewById(R.id.micButton);
        micBtn.setOnClickListener(v -> startVoiceTrigger());
        loadLatestVideo();
    }
    private void startVoiceTrigger() {
        Intent intent = new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
        intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
        intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE, "hi-IN");
        startActivityForResult(intent, REQ_SPEECH);
    }
    private void loadLatestVideo() {
        File f = new File("/storage/emulated/0/Download/agent_final_real_edit.mp4");
        if (f.exists()) {
            videoView.setVideoURI(Uri.fromFile(f));
            videoView.start();
            statusText.setText("Ready: agent_final_real_edit.mp4");
        } else {
            statusText.setText("Waiting for local render in Downloads");
        }
    }
    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode == REQ_SPEECH && resultCode == RESULT_OK && data != null) {
            ArrayList<String> matches = data.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS);
            String spoken = (matches != null && !matches.isEmpty()) ? matches.get(0) : "";
            statusText.setText("Voice: " + spoken);
            loadLatestVideo();
        }
    }
}
