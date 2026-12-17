package uz.kids.uchimslova;

import android.Manifest;
import android.animation.ValueAnimator;
import android.app.Activity;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.speech.RecognitionListener;
import android.speech.RecognizerIntent;
import android.speech.SpeechRecognizer;
import android.view.Gravity;
import android.view.View;
import android.view.animation.DecelerateInterpolator;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.TextView;

import java.util.ArrayList;
import java.util.Random;

/**
 * Экран урока: картинка, под ней слово; звучит название, ребёнок повторяет.
 * Правильно — конфетти и следующая картинка. Кнопки ◀ ▶ листают в любой момент.
 */
public class LearnActivity extends Activity {
    private static final int REQ_MIC = 7;
    private static final int GREEN = 0xFF43A047, RED = 0xFFFF5252, ORANGE = 0xFFFF9800, BLUE = 0xFF2196F3;

    private final Handler h = new Handler(Looper.getMainLooper());
    private final Random rnd = new Random();
    private Catalog.Category cat;
    private int idx;
    private Voice voice;
    private SpeechRecognizer recognizer;
    private boolean listening, solved, canRecognize, paused;
    private int attempts;
    private ValueAnimator micPulse;

    private FrameLayout card;
    private ImageView image;
    private TextView name, hint, progress;
    private RoundButton mic, prev, next, speaker;
    private ConfettiView confetti;
    private View finishOverlay;

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        cat = Catalog.load(this).get(getIntent().getIntExtra("cat", 0));
        idx = b != null ? b.getInt("idx") : 0;
        voice = new Voice(this);
        canRecognize = SpeechRecognizer.isRecognitionAvailable(this);
        buildUi();
        if (canRecognize && Build.VERSION.SDK_INT >= 23
                && checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
            requestPermissions(new String[]{Manifest.permission.RECORD_AUDIO}, REQ_MIC);
        } else {
            h.postDelayed(() -> showItem(idx, 0), 300);
        }
    }

    @Override public void onRequestPermissionsResult(int code, String[] perms, int[] res) {
        if (code == REQ_MIC) showItem(idx, 0);
    }

    @Override protected void onSaveInstanceState(Bundle out) {
        super.onSaveInstanceState(out);
        out.putInt("idx", idx);
    }

    @Override protected void onResume() {
        super.onResume();
        Ui.fullscreen(this);
        if (paused) {
            paused = false;
            setHint(canListen() ? "Нажми на микрофон и скажи слово" : "Слушай и нажимай ▶");
        }
    }

    @Override protected void onPause() {
        super.onPause();
        paused = true;
        h.removeCallbacksAndMessages(null);
        voice.stop();
        stopListening();
        if (recognizer != null) { recognizer.destroy(); recognizer = null; }
    }

    // ------------------------------------------------------------------ интерфейс

    private void buildUi() {
        int color = cat.color;
        FrameLayout root = new FrameLayout(this);
        root.setBackground(Ui.gradient(Ui.lighten(color, 0.45f), color));

        LinearLayout col = new LinearLayout(this);
        col.setOrientation(LinearLayout.VERTICAL);
        int pad = Ui.dp(this, 14);
        col.setPadding(pad, Ui.dp(this, 30), pad, Ui.dp(this, 20));

        // верхняя панель: домой · название категории · звёздочки
        LinearLayout top = new LinearLayout(this);
        top.setGravity(Gravity.CENTER_VERTICAL);
        RoundButton home = new RoundButton(this, 0xFFFFFFFF);
        home.setIcon(Catalog.image(this, "ui_home"));
        home.setOnClickListener(v -> finish());
        top.addView(home, new LinearLayout.LayoutParams(Ui.dp(this, 58), Ui.dp(this, 58)));
        TextView title = Ui.text(this, cat.title, 20, 0xFFFFFFFF);
        title.setGravity(Gravity.CENTER);
        top.addView(title, new LinearLayout.LayoutParams(0, -2, 1f));
        LinearLayout chip = new LinearLayout(this);
        chip.setGravity(Gravity.CENTER_VERTICAL);
        chip.setBackground(Ui.round(0x33FFFFFF, Ui.dp(this, 20)));
        chip.setPadding(Ui.dp(this, 8), Ui.dp(this, 4), Ui.dp(this, 12), Ui.dp(this, 4));
        ImageView star = new ImageView(this);
        star.setImageBitmap(Catalog.image(this, "ui_star"));
        chip.addView(star, new LinearLayout.LayoutParams(Ui.dp(this, 28), Ui.dp(this, 28)));
        progress = Ui.text(this, "", 18, 0xFFFFFFFF);
        chip.addView(progress);
        top.addView(chip);
        col.addView(top);

        // карточка: картинка и слово под ней
        card = new FrameLayout(this);
        card.setBackground(Ui.round(0xFFFFFFFF, Ui.dp(this, 36)));
        card.setElevation(Ui.dp(this, 10));
        LinearLayout inner = new LinearLayout(this);
        inner.setOrientation(LinearLayout.VERTICAL);
        inner.setGravity(Gravity.CENTER_HORIZONTAL);
        inner.setPadding(pad, pad, pad, pad);
        image = new ImageView(this);
        image.setScaleType(ImageView.ScaleType.FIT_CENTER);
        image.setOnClickListener(v -> { Ui.bounce(image); repeatPrompt(); });
        inner.addView(image, new LinearLayout.LayoutParams(-1, 0, 1f));
        name = Ui.text(this, "", 46, Ui.darken(color, 0.25f));
        name.setGravity(Gravity.CENTER);
        name.setShadowLayer(0, 0, 0, 0);
        name.setOnClickListener(v -> { Ui.bounce(name); repeatPrompt(); });
        inner.addView(name, new LinearLayout.LayoutParams(-1, -2));
        card.addView(inner);
        LinearLayout.LayoutParams clp = new LinearLayout.LayoutParams(-1, 0, 1f);
        clp.setMargins(Ui.dp(this, 4), Ui.dp(this, 14), Ui.dp(this, 4), Ui.dp(this, 10));
        col.addView(card, clp);

        hint = Ui.text(this, "", 20, 0xFFFFFFFF);
        hint.setGravity(Gravity.CENTER);
        hint.setMinLines(2);
        col.addView(hint, new LinearLayout.LayoutParams(-1, -2));

        // нижние кнопки: ◀  🔊  🎤  ▶
        LinearLayout bottom = new LinearLayout(this);
        bottom.setGravity(Gravity.CENTER);
        prev = new RoundButton(this, ORANGE);
        prev.setArrow(RoundButton.ARROW_LEFT);
        prev.setOnClickListener(v -> { Ui.bounce(v); if (idx > 0) showItem(idx - 1, -1); });
        speaker = new RoundButton(this, BLUE);
        speaker.setIcon(Catalog.image(this, "ui_speaker"));
        speaker.setOnClickListener(v -> { Ui.bounce(v); repeatPrompt(); });
        mic = new RoundButton(this, canRecognize ? RED : 0xFFBDBDBD);
        mic.setIcon(Catalog.image(this, "ui_mic"));
        mic.setEnabled(canRecognize);
        mic.setOnClickListener(v -> onMic());
        next = new RoundButton(this, GREEN);
        next.setArrow(RoundButton.ARROW_RIGHT);
        next.setOnClickListener(v -> { Ui.bounce(v); goNext(); });
        addBtn(bottom, prev, 70);
        addBtn(bottom, speaker, 78);
        addBtn(bottom, mic, 112);
        addBtn(bottom, next, 70);
        LinearLayout.LayoutParams blp = new LinearLayout.LayoutParams(-1, -2);
        blp.topMargin = Ui.dp(this, 6);
        col.addView(bottom, blp);

        root.addView(col, new FrameLayout.LayoutParams(-1, -1));
        confetti = new ConfettiView(this);
        root.addView(confetti, new FrameLayout.LayoutParams(-1, -1));
        setContentView(root);
    }

    private void addBtn(LinearLayout row, View v, int sizeDp) {
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(Ui.dp(this, sizeDp), Ui.dp(this, sizeDp));
        lp.setMargins(Ui.dp(this, 5), 0, Ui.dp(this, 5), 0);
        row.addView(v, lp);
    }

    private void setHint(String s) { hint.setText(s); }

    private Catalog.Item item() { return cat.items.get(idx); }

    private void updateProgress() {
        progress.setText(" " + Catalog.learnedCount(this, cat) + "/" + cat.items.size());
        prev.setEnabled(idx > 0);
        prev.invalidate();
    }

    // ------------------------------------------------------------------ ход игры

    private void showItem(int i, int dir) {
        hideFinish();
        h.removeCallbacksAndMessages(null);
        voice.stop();
        stopListening();
        idx = i;
        solved = false;
        attempts = 0;
        Catalog.Item it = item();
        image.setImageBitmap(Catalog.image(this, it.id));
        name.setText(it.name);
        updateProgress();
        card.animate().cancel();
        if (dir != 0) {
            card.setTranslationX(dir * getResources().getDisplayMetrics().widthPixels);
            card.setRotation(dir * 8);
            card.animate().translationX(0).rotation(0).setDuration(420)
                    .setInterpolator(new DecelerateInterpolator(1.6f)).start();
        } else {
            Ui.pop(card);
        }
        setHint("Слушай!");
        h.postDelayed(this::repeatPrompt, dir != 0 ? 380 : 200);
    }

    /** Назвать слово и попросить повторить, затем слушать ребёнка. */
    private void repeatPrompt() {
        stopListening();
        setHint("Слушай!");
        Ui.bounce(image);
        voice.play(() -> h.postDelayed(this::afterPrompt, 150), item().id, "repeat");
    }

    private void afterPrompt() {
        if (solved || paused) return;
        if (canListen()) startListening();
        else setHint(canRecognize ? "Нажми на микрофон и скажи слово" : "Слушай и нажимай ▶");
    }

    private boolean canListen() {
        return canRecognize && (Build.VERSION.SDK_INT < 23
                || checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED);
    }

    private void onMic() {
        Ui.bounce(mic);
        if (listening) { stopListening(); setHint("Нажми на микрофон и скажи слово"); return; }
        if (!canListen()) {
            if (Build.VERSION.SDK_INT >= 23) requestPermissions(new String[]{Manifest.permission.RECORD_AUDIO}, REQ_MIC);
            return;
        }
        voice.stop();
        attempts = 0;
        startListening();
    }

    private void goNext() {
        if (idx < cat.items.size() - 1) showItem(idx + 1, 1);
        else showFinish();
    }

    // ------------------------------------------------------------------ распознавание речи

    private void startListening() {
        if (paused || solved) return;
        if (recognizer == null) {
            recognizer = SpeechRecognizer.createSpeechRecognizer(this);
            recognizer.setRecognitionListener(listener);
        }
        Intent in = new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
        in.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
        in.putExtra(RecognizerIntent.EXTRA_LANGUAGE, "ru-RU");
        in.putExtra(RecognizerIntent.EXTRA_LANGUAGE_PREFERENCE, "ru-RU");
        in.putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 5);
        in.putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, true);
        in.putExtra(RecognizerIntent.EXTRA_CALLING_PACKAGE, getPackageName());
        in.putExtra(RecognizerIntent.EXTRA_SPEECH_INPUT_COMPLETE_SILENCE_LENGTH_MILLIS, 1200L);
        try {
            recognizer.startListening(in);
        } catch (Exception e) {
            setHint("Нажми на микрофон и скажи слово");
            return;
        }
        listening = true;
        mic.setColor(GREEN);
        if (micPulse == null) micPulse = Ui.pulse(mic);
        setHint("Скажи: «" + item().name + "»");
    }

    private void stopListening() {
        if (micPulse != null) {
            micPulse.cancel();
            micPulse = null;
            mic.setScaleX(1f);
            mic.setScaleY(1f);
        }
        if (canRecognize) mic.setColor(RED);
        if (listening && recognizer != null) {
            try { recognizer.cancel(); } catch (Exception ignored) { }
        }
        listening = false;
    }

    private void heard(ArrayList<String> results, boolean partial) {
        if (solved || !listening) return;
        if (Matcher.matches(results, item().name)) {
            stopListening();
            success();
        } else if (!partial) {
            stopListening();
            fail();
        }
    }

    private void success() {
        solved = true;
        Catalog.markLearned(this, item().id);
        updateProgress();
        confetti.burst();
        Ui.bounce(card);
        Ui.wiggle(image);
        setHint("Молодец! ⭐");
        voice.play(() -> h.postDelayed(this::goNext, 500), "sfx_ok", "good" + (1 + rnd.nextInt(4)));
    }

    private void fail() {
        attempts++;
        Ui.wiggle(image);
        if (attempts < 3) {
            setHint("Попробуй ещё раз!");
            voice.play(() -> h.postDelayed(this::startListening, 150), "retry", item().id);
        } else {
            setHint("Нажми на микрофон и скажи слово\nили нажми ▶");
        }
    }

    private final RecognitionListener listener = new Listener();

    private final class Listener implements RecognitionListener {
        @Override public void onReadyForSpeech(Bundle p) { }
        @Override public void onBeginningOfSpeech() { }
        @Override public void onRmsChanged(float rms) { }
        @Override public void onBufferReceived(byte[] b) { }
        @Override public void onEndOfSpeech() { }
        @Override public void onError(int error) {
            if (!listening) return;
            if (error == SpeechRecognizer.ERROR_NO_MATCH || error == SpeechRecognizer.ERROR_SPEECH_TIMEOUT) {
                stopListening();
                fail();
            } else if (error == SpeechRecognizer.ERROR_RECOGNIZER_BUSY) {
                stopListening();
                h.postDelayed(LearnActivity.this::startListening, 500);
            } else if (error == SpeechRecognizer.ERROR_NETWORK || error == SpeechRecognizer.ERROR_NETWORK_TIMEOUT
                    || error == SpeechRecognizer.ERROR_SERVER) {
                stopListening();
                setHint("Нет интернета для распознавания.\nСлушай и нажимай ▶");
            } else {
                stopListening();
                setHint("Нажми на микрофон и скажи слово");
            }
        }
        @Override public void onResults(Bundle r) {
            heard(r.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION), false);
        }
        @Override public void onPartialResults(Bundle r) {
            ArrayList<String> p = r.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION);
            if (p != null && !p.isEmpty()) heard(p, true);
        }
        @Override public void onEvent(int t, Bundle p) { }
    }

    // ------------------------------------------------------------------ финал категории

    private void showFinish() {
        voice.stop();
        stopListening();
        FrameLayout root = (FrameLayout) confetti.getParent();
        if (finishOverlay == null) {
            FrameLayout ov = new FrameLayout(this);
            ov.setBackgroundColor(0x99000000);
            ov.setClickable(true);
            LinearLayout box = new LinearLayout(this);
            box.setOrientation(LinearLayout.VERTICAL);
            box.setGravity(Gravity.CENTER_HORIZONTAL);
            box.setBackground(Ui.round(0xFFFFFFFF, Ui.dp(this, 36)));
            int p = Ui.dp(this, 22);
            box.setPadding(p, p, p, p);
            ImageView trophy = new ImageView(this);
            trophy.setImageBitmap(Catalog.image(this, "ui_trophy"));
            box.addView(trophy, new LinearLayout.LayoutParams(Ui.dp(this, 150), Ui.dp(this, 150)));
            TextView t = Ui.text(this, "Молодец!", 40, 0xFFE91E63);
            t.setGravity(Gravity.CENTER);
            box.addView(t);
            TextView s = Ui.text(this, "", 22, 0xFFFF9800);
            s.setTag("score");
            s.setGravity(Gravity.CENTER);
            box.addView(s);
            LinearLayout btns = new LinearLayout(this);
            btns.setGravity(Gravity.CENTER);
            btns.setPadding(0, Ui.dp(this, 16), 0, 0);
            RoundButton again = new RoundButton(this, ORANGE);
            again.setArrow(RoundButton.ARROW_LEFT);
            again.setOnClickListener(v -> showItem(0, 1));
            RoundButton home = new RoundButton(this, GREEN);
            home.setIcon(Catalog.image(this, "ui_home"));
            home.setOnClickListener(v -> finish());
            addBtn(btns, again, 84);
            addBtn(btns, home, 84);
            box.addView(btns);
            FrameLayout.LayoutParams lp = new FrameLayout.LayoutParams(Ui.dp(this, 310), -2, Gravity.CENTER);
            ov.addView(box, lp);
            finishOverlay = ov;
            root.addView(ov, root.indexOfChild(confetti), new FrameLayout.LayoutParams(-1, -1));
        }
        TextView score = finishOverlay.findViewWithTag("score");
        score.setText("⭐ " + Catalog.learnedCount(this, cat) + " из " + cat.items.size());
        finishOverlay.setVisibility(View.VISIBLE);
        Ui.pop(((FrameLayout) finishOverlay).getChildAt(0));
        confetti.burst();
        setHint("");
        voice.play(null, "sfx_ok", "finish");
    }

    private void hideFinish() {
        if (finishOverlay != null) finishOverlay.setVisibility(View.GONE);
    }

    @SuppressWarnings("deprecation")
    @Override public void onBackPressed() {
        if (finishOverlay != null && finishOverlay.getVisibility() == View.VISIBLE) finish();
        else super.onBackPressed();
    }
}
