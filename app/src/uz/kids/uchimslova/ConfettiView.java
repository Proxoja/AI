package uz.kids.uchimslova;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Path;
import android.view.View;

import java.util.Random;

/** Конфетти и звёздочки, когда ребёнок ответил правильно. */
final class ConfettiView extends View {
    private static final int[] COLORS = {0xFFFF5252, 0xFFFFD740, 0xFF69F0AE, 0xFF40C4FF, 0xFFE040FB, 0xFFFF6E40, 0xFFFFFFFF};
    private static final int N = 90;
    private final float[] x = new float[N], y = new float[N], vx = new float[N], vy = new float[N],
            rot = new float[N], vr = new float[N], size = new float[N];
    private final int[] col = new int[N];
    private final boolean[] star = new boolean[N];
    private final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Random rnd = new Random();
    private final Path starPath = new Path();
    private long start, last;
    private boolean running;

    ConfettiView(Context c) {
        super(c);
        setClickable(false);
        for (int i = 0; i < 10; i++) {
            double a = Math.PI / 2 + i * Math.PI / 5;
            float r = (i % 2 == 0) ? 1f : 0.45f;
            float px = (float) (Math.cos(a) * r), py = (float) (-Math.sin(a) * r);
            if (i == 0) starPath.moveTo(px, py); else starPath.lineTo(px, py);
        }
        starPath.close();
    }

    void burst() {
        float w = getWidth(), h = getHeight();
        if (w == 0) return;
        for (int i = 0; i < N; i++) {
            boolean left = i % 2 == 0;
            x[i] = left ? w * 0.1f : w * 0.9f;
            y[i] = h * 0.55f;
            double ang = Math.toRadians(left ? -60 - rnd.nextInt(25) : -120 + rnd.nextInt(25));
            float sp = w * (0.9f + rnd.nextFloat() * 0.9f);
            vx[i] = (float) Math.cos(ang) * sp;
            vy[i] = (float) Math.sin(ang) * sp;
            rot[i] = rnd.nextFloat() * 360;
            vr[i] = (rnd.nextFloat() - 0.5f) * 720;
            size[i] = Ui.dp(getContext(), 6 + rnd.nextInt(8));
            col[i] = COLORS[rnd.nextInt(COLORS.length)];
            star[i] = rnd.nextInt(3) == 0;
        }
        start = last = System.nanoTime();
        running = true;
        postInvalidateOnAnimation();
    }

    @Override protected void onDraw(Canvas c) {
        if (!running) return;
        long now = System.nanoTime();
        float dt = (now - last) / 1e9f;
        last = now;
        float t = (now - start) / 1e9f;
        float g = getHeight() * 1.6f;
        int alpha = t > 1.8f ? Math.max(0, (int) (255 * (2.6f - t) / 0.8f)) : 255;
        for (int i = 0; i < N; i++) {
            vy[i] += g * dt;
            vx[i] *= 0.99f;
            x[i] += vx[i] * dt;
            y[i] += vy[i] * dt;
            rot[i] += vr[i] * dt;
            p.setColor(col[i]);
            p.setAlpha(alpha);
            c.save();
            c.translate(x[i], y[i]);
            c.rotate(rot[i]);
            if (star[i]) {
                c.scale(size[i] * 1.3f, size[i] * 1.3f);
                c.drawPath(starPath, p);
            } else {
                c.drawRect(-size[i] / 2, -size[i] / 4, size[i] / 2, size[i] / 4, p);
            }
            c.restore();
        }
        if (t < 2.6f) postInvalidateOnAnimation(); else running = false;
    }
}
