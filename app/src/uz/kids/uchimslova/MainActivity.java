package uz.kids.uchimslova;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.graphics.Bitmap;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import java.util.List;

/** Главный экран: большие яркие плитки категорий. */
public class MainActivity extends Activity {
    private Voice voice;
    private LinearLayout grid;
    private boolean greeted;

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        voice = new Voice(this);
        greeted = b != null && b.getBoolean("greeted");

        FrameLayout root = new FrameLayout(this);
        root.setBackground(Ui.gradient(0xFFFFF3C4, 0xFFFFD1E8));

        ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(true);
        LinearLayout col = new LinearLayout(this);
        col.setOrientation(LinearLayout.VERTICAL);
        col.setGravity(Gravity.CENTER_HORIZONTAL);
        int pad = Ui.dp(this, 14);
        col.setPadding(pad, Ui.dp(this, 36), pad, pad * 2);

        LinearLayout header = new LinearLayout(this);
        header.setGravity(Gravity.CENTER);
        ImageView party = new ImageView(this);
        party.setImageBitmap(Catalog.image(this, "ui_party"));
        header.addView(party, new LinearLayout.LayoutParams(Ui.dp(this, 56), Ui.dp(this, 56)));
        TextView title = Ui.text(this, "Учим слова!", 36, 0xFFE91E63);
        title.setPadding(Ui.dp(this, 8), 0, 0, 0);
        header.addView(title);
        // Долгое нажатие на заголовок — для родителей: сбросить звёздочки.
        header.setOnLongClickListener(v -> { askReset(); return true; });
        header.setOnClickListener(v -> { Ui.wiggle(party); voice.play(null, "hello"); });
        col.addView(header);

        grid = new LinearLayout(this);
        grid.setOrientation(LinearLayout.VERTICAL);
        LinearLayout.LayoutParams glp = new LinearLayout.LayoutParams(-1, -2);
        glp.topMargin = Ui.dp(this, 16);
        col.addView(grid, glp);

        scroll.addView(col);
        root.addView(scroll);
        setContentView(root);
    }

    @Override protected void onResume() {
        super.onResume();
        Ui.fullscreen(this);
        buildTiles();
        if (!greeted) {
            greeted = true;
            grid.postDelayed(() -> voice.play(null, "hello"), 400);
        }
    }

    @Override protected void onSaveInstanceState(Bundle out) {
        super.onSaveInstanceState(out);
        out.putBoolean("greeted", greeted);
    }

    @Override protected void onPause() {
        super.onPause();
        voice.stop();
    }

    private void buildTiles() {
        grid.removeAllViews();
        List<Catalog.Category> cats = Catalog.load(this);
        LinearLayout row = null;
        for (int i = 0; i < cats.size(); i++) {
            if (i % 2 == 0) {
                row = new LinearLayout(this);
                row.setGravity(Gravity.CENTER);
                grid.addView(row, new LinearLayout.LayoutParams(-1, -2));
            }
            View tile = tile(cats.get(i), i);
            int w = (getResources().getDisplayMetrics().widthPixels - Ui.dp(this, 28)) / 2;
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(w - Ui.dp(this, 12), (int) (w * 1.08f));
            lp.setMargins(Ui.dp(this, 6), Ui.dp(this, 6), Ui.dp(this, 6), Ui.dp(this, 6));
            row.addView(tile, lp);
            Ui.pop(tile);
        }
    }

    private View tile(final Catalog.Category c, final int index) {
        LinearLayout t = new LinearLayout(this);
        t.setOrientation(LinearLayout.VERTICAL);
        t.setGravity(Gravity.CENTER);
        t.setBackground(Ui.gradient(Ui.lighten(c.color, 0.25f), Ui.darken(c.color, 0.08f)));
        ((android.graphics.drawable.GradientDrawable) t.getBackground()).setCornerRadius(Ui.dp(this, 28));
        t.setElevation(Ui.dp(this, 6));
        int p = Ui.dp(this, 8);
        t.setPadding(p, p, p, p);

        ImageView img = new ImageView(this);
        Bitmap bmp = Catalog.image(this, "cat_" + c.id);
        img.setImageBitmap(bmp);
        img.setScaleType(ImageView.ScaleType.FIT_CENTER);
        t.addView(img, new LinearLayout.LayoutParams(-1, 0, 1f));

        TextView name = Ui.text(this, c.title, 19, 0xFFFFFFFF);
        name.setGravity(Gravity.CENTER);
        name.setShadowLayer(Ui.dp(this, 3), 0, Ui.dp(this, 2), 0x66000000);
        t.addView(name);

        LinearLayout stars = new LinearLayout(this);
        stars.setGravity(Gravity.CENTER);
        ImageView st = new ImageView(this);
        st.setImageBitmap(Catalog.image(this, "ui_star"));
        stars.addView(st, new LinearLayout.LayoutParams(Ui.dp(this, 22), Ui.dp(this, 22)));
        TextView cnt = Ui.text(this, " " + Catalog.learnedCount(this, c) + " / " + c.items.size(), 16, 0xFFFFFFFF);
        stars.addView(cnt);
        t.addView(stars);

        t.setOnClickListener(v -> {
            Ui.bounce(v);
            voice.play(() -> open(index), "sfx_tap", "cat_" + c.id);
        });
        return t;
    }

    private void open(int index) {
        Intent i = new Intent(this, LearnActivity.class);
        i.putExtra("cat", index);
        startActivity(i);
    }

    private void askReset() {
        new AlertDialog.Builder(this)
                .setTitle("Для родителей")
                .setMessage("Сбросить все звёздочки и начать заново?")
                .setPositiveButton("Сбросить", (d, w) -> { Catalog.reset(this); buildTiles(); })
                .setNegativeButton("Отмена", null)
                .show();
    }
}
