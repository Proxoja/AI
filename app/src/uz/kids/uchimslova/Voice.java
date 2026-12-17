package uz.kids.uchimslova;

import android.content.Context;
import android.content.res.AssetFileDescriptor;
import android.media.AudioAttributes;
import android.media.MediaPlayer;

import java.util.ArrayDeque;

/** Проигрывает записанные фразы из assets/audio одну за другой. */
final class Voice {
    private final Context ctx;
    private final ArrayDeque<String> queue = new ArrayDeque<>();
    private MediaPlayer player;
    private Runnable onDone;
    private int generation;

    Voice(Context ctx) { this.ctx = ctx.getApplicationContext(); }

    boolean isPlaying() { return player != null; }

    /** Остановить текущее и проиграть список файлов (без .ogg); по окончании вызвать done. */
    void play(Runnable done, String... names) {
        stop();
        for (String n : names) queue.add(n);
        onDone = done;
        next(generation);
    }

    void stop() {
        generation++;
        queue.clear();
        onDone = null;
        release();
    }

    private void release() {
        if (player != null) {
            try { player.stop(); } catch (Exception ignored) { }
            player.release();
            player = null;
        }
    }

    private void next(final int gen) {
        if (gen != generation) return;
        release();
        String name = queue.poll();
        if (name == null) {
            Runnable r = onDone;
            onDone = null;
            if (r != null) r.run();
            return;
        }
        try (AssetFileDescriptor afd = ctx.getAssets().openFd("audio/" + name + ".ogg")) {
            MediaPlayer mp = new MediaPlayer();
            mp.setAudioAttributes(new AudioAttributes.Builder()
                    .setUsage(AudioAttributes.USAGE_GAME)
                    .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build());
            mp.setDataSource(afd.getFileDescriptor(), afd.getStartOffset(), afd.getLength());
            mp.setOnCompletionListener(m -> next(gen));
            mp.setOnErrorListener((m, w, e) -> { next(gen); return true; });
            mp.prepare();
            player = mp;
            mp.start();
        } catch (Exception e) {
            next(gen);
        }
    }
}
