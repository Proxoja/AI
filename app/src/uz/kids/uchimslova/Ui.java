package uz.kids.uchimslova;

import android.animation.AnimatorSet;
import android.animation.ObjectAnimator;
import android.animation.ValueAnimator;
import android.app.Activity;
import android.content.Context;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Build;
import android.util.TypedValue;
import android.view.View;
import android.view.Window;
import android.view.animation.OvershootInterpolator;
import android.widget.TextView;

/** Общие помощники интерфейса. */
final class Ui {
    static int dp(Context c, float v) {
        return (int) TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, v, c.getResources().getDisplayMetrics());
    }

    static GradientDrawable round(int color, float radiusPx) {
        GradientDrawable d = new GradientDrawable();
        d.setColor(color);
        d.setCornerRadius(radiusPx);
        return d;
    }

    static GradientDrawable gradient(int top, int bottom) {
        return new GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, new int[]{top, bottom});
    }

    static int lighten(int c, float k) {
        int r = Color.red(c), g = Color.green(c), b = Color.blue(c);
        return Color.rgb(r + (int) ((255 - r) * k), g + (int) ((255 - g) * k), b + (int) ((255 - b) * k));
    }

    static int darken(int c, float k) {
        return Color.rgb((int) (Color.red(c) * (1 - k)), (int) (Color.green(c) * (1 - k)), (int) (Color.blue(c) * (1 - k)));
    }

    static Typeface bold() {
        return Typeface.create("sans-serif-black", Typeface.BOLD);
    }

    static TextView text(Context c, String s, float sp, int color) {
        TextView t = new TextView(c);
        t.setText(s);
        t.setTextSize(TypedValue.COMPLEX_UNIT_SP, sp);
        t.setTextColor(color);
        t.setTypeface(bold());
        t.setShadowLayer(dp(c, 3), 0, dp(c, 2), 0x40000000);
        return t;
    }

    /** Весёлое «подпрыгивание» при нажатии. */
    static void bounce(View v) {
        v.animate().cancel();
        v.setScaleX(0.85f);
        v.setScaleY(0.85f);
        v.animate().scaleX(1f).scaleY(1f).setDuration(380).setInterpolator(new OvershootInterpolator(3f)).start();
    }

    static void pop(View v) {
        v.setScaleX(0.3f);
        v.setScaleY(0.3f);
        v.setAlpha(0f);
        v.animate().scaleX(1f).scaleY(1f).alpha(1f).setDuration(450).setInterpolator(new OvershootInterpolator(2.2f)).start();
    }

    static ValueAnimator pulse(View v) {
        ObjectAnimator x = ObjectAnimator.ofFloat(v, "scaleX", 1f, 1.12f);
        ObjectAnimator y = ObjectAnimator.ofFloat(v, "scaleY", 1f, 1.12f);
        for (ObjectAnimator a : new ObjectAnimator[]{x, y}) {
            a.setRepeatCount(ValueAnimator.INFINITE);
            a.setRepeatMode(ValueAnimator.REVERSE);
            a.setDuration(520);
        }
        AnimatorSet s = new AnimatorSet();
        s.playTogether(x, y);
        s.start();
        return x;
    }

    static void wiggle(View v) {
        ObjectAnimator a = ObjectAnimator.ofFloat(v, "rotation", 0, -8, 8, -6, 6, -3, 3, 0);
        a.setDuration(700);
        a.start();
    }

    /** Полноэкранный режим без системных панелей — малыш не нажмёт лишнего. */
    @SuppressWarnings("deprecation")
    static void fullscreen(Activity a) {
        Window w = a.getWindow();
        w.addFlags(android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        if (Build.VERSION.SDK_INT >= 21) w.setStatusBarColor(Color.TRANSPARENT);
        w.getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
                | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_FULLSCREEN
                | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
                | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN);
    }

    private Ui() {}
}
