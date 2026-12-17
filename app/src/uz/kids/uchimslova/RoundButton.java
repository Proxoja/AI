package uz.kids.uchimslova;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.RectF;
import android.view.View;

/** Большая круглая кнопка: 3D-картинка или стрелка «назад/вперёд». */
final class RoundButton extends View {
    static final int ARROW_LEFT = -1, ARROW_RIGHT = 1, NONE = 0;

    private final Paint fill = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint rim = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint shadow = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint arrowPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint bmpPaint = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.FILTER_BITMAP_FLAG);
    private Bitmap icon;
    private int arrow = NONE;
    private int color;

    RoundButton(Context c, int color) {
        super(c);
        setColor(color);
        shadow.setColor(0x33000000);
        rim.setStyle(Paint.Style.STROKE);
        rim.setColor(0xFFFFFFFF);
        arrowPaint.setColor(0xFFFFFFFF);
        setClickable(true);
    }

    void setColor(int c) {
        color = c;
        fill.setColor(c);
        invalidate();
    }

    void setIcon(Bitmap b) { icon = b; invalidate(); }

    void setArrow(int dir) { arrow = dir; invalidate(); }

    @Override protected void onDraw(Canvas cv) {
        float w = getWidth(), h = getHeight();
        float r = Math.min(w, h) / 2f - Ui.dp(getContext(), 4);
        float cx = w / 2f, cy = h / 2f - Ui.dp(getContext(), 2);
        cv.drawCircle(cx, cy + Ui.dp(getContext(), 4), r, shadow);
        fill.setColor(isEnabled() ? color : 0xFFBDBDBD);
        cv.drawCircle(cx, cy, r, fill);
        // блик сверху — для объёма
        Paint gloss = new Paint(Paint.ANTI_ALIAS_FLAG);
        gloss.setColor(0x33FFFFFF);
        cv.drawOval(new RectF(cx - r * 0.7f, cy - r * 0.9f, cx + r * 0.7f, cy - r * 0.1f), gloss);
        rim.setStrokeWidth(Ui.dp(getContext(), 4));
        cv.drawCircle(cx, cy, r - rim.getStrokeWidth() / 2, rim);
        if (icon != null) {
            float s = r * 1.15f;
            cv.drawBitmap(icon, null, new RectF(cx - s / 2 * 1.1f, cy - s / 2 * 1.1f, cx + s / 2 * 1.1f, cy + s / 2 * 1.1f), bmpPaint);
        } else if (arrow != NONE) {
            Path p = new Path();
            float a = r * 0.45f;
            if (arrow == ARROW_RIGHT) {
                p.moveTo(cx - a * 0.6f, cy - a); p.lineTo(cx + a, cy); p.lineTo(cx - a * 0.6f, cy + a);
            } else {
                p.moveTo(cx + a * 0.6f, cy - a); p.lineTo(cx - a, cy); p.lineTo(cx + a * 0.6f, cy + a);
            }
            p.close();
            arrowPaint.setPathEffect(new android.graphics.CornerPathEffect(Ui.dp(getContext(), 6)));
            cv.drawPath(p, arrowPaint);
        }
    }
}
