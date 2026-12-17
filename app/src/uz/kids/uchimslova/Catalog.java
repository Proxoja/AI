package uz.kids.uchimslova;

import android.content.Context;
import android.content.SharedPreferences;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Color;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/** Каталог категорий и слов (assets/catalog.json) и прогресс ребёнка. */
final class Catalog {
    static final class Item {
        final String id, name;
        Item(String id, String name) { this.id = id; this.name = name; }
    }

    static final class Category {
        final String id, title;
        final int color;
        final List<Item> items = new ArrayList<>();
        Category(String id, String title, int color) { this.id = id; this.title = title; this.color = color; }
    }

    private static List<Category> cache;

    static synchronized List<Category> load(Context ctx) {
        if (cache != null) return cache;
        List<Category> list = new ArrayList<>();
        try {
            JSONArray arr = new JSONArray(readAsset(ctx, "catalog.json"));
            for (int i = 0; i < arr.length(); i++) {
                JSONObject c = arr.getJSONObject(i);
                Category cat = new Category(c.getString("id"), c.getString("title"), Color.parseColor(c.getString("color")));
                JSONArray items = c.getJSONArray("items");
                for (int j = 0; j < items.length(); j++) {
                    JSONObject it = items.getJSONObject(j);
                    cat.items.add(new Item(it.getString("id"), it.getString("name")));
                }
                list.add(cat);
            }
        } catch (Exception e) {
            throw new RuntimeException(e);
        }
        cache = list;
        return list;
    }

    static Bitmap image(Context ctx, String name) {
        try (InputStream in = ctx.getAssets().open("img/" + name + ".webp")) {
            return BitmapFactory.decodeStream(in);
        } catch (Exception e) {
            return null;
        }
    }

    private static String readAsset(Context ctx, String path) throws Exception {
        try (InputStream in = ctx.getAssets().open(path)) {
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            byte[] buf = new byte[8192];
            int n;
            while ((n = in.read(buf)) > 0) out.write(buf, 0, n);
            return out.toString("UTF-8");
        }
    }

    // ---- прогресс: какие слова ребёнок уже правильно повторил ----

    private static SharedPreferences prefs(Context ctx) {
        return ctx.getSharedPreferences("progress", Context.MODE_PRIVATE);
    }

    static Set<String> learned(Context ctx) {
        return new HashSet<>(prefs(ctx).getStringSet("learned", new HashSet<String>()));
    }

    static void markLearned(Context ctx, String id) {
        Set<String> s = learned(ctx);
        if (s.add(id)) prefs(ctx).edit().putStringSet("learned", s).apply();
    }

    static int learnedCount(Context ctx, Category c) {
        Set<String> s = learned(ctx);
        int n = 0;
        for (Item it : c.items) if (s.contains(it.id)) n++;
        return n;
    }

    static void reset(Context ctx) {
        prefs(ctx).edit().clear().apply();
    }

    private Catalog() {}
}
