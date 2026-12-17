package uz.kids.uchimslova;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

import android.content.Intent;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.view.View;
import android.widget.TextView;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.RuntimeEnvironment;
import org.robolectric.android.controller.ActivityController;
import org.robolectric.annotation.Config;
import org.robolectric.annotation.GraphicsMode;
import org.robolectric.shadows.ShadowLooper;

import java.io.File;
import java.io.FileOutputStream;
import java.lang.reflect.Method;
import java.util.Arrays;
import java.util.List;

/** Ekranlarni haqiqiy Android kodida ishga tushirib, skrinshot oladi va o'yin mantig'ini tekshiradi. */
@RunWith(RobolectricTestRunner.class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = 34, qualifiers = "w393dp-h851dp-xhdpi")
public class ScreensTest {

    private static void shot(android.app.Activity a, String name) throws Exception {
        View root = a.getWindow().getDecorView();
        ShadowLooper.idleMainLooper(3, java.util.concurrent.TimeUnit.SECONDS);
        Bitmap bmp = Bitmap.createBitmap(root.getWidth(), root.getHeight(), Bitmap.Config.ARGB_8888);
        root.draw(new Canvas(bmp));
        File dir = new File(System.getProperty("user.dir"), "build/screens");
        dir.mkdirs();
        try (FileOutputStream out = new FileOutputStream(new File(dir, name + ".png"))) {
            bmp.compress(Bitmap.CompressFormat.PNG, 100, out);
        }
    }

    private static Object call(Object o, String m) throws Exception {
        Method mm = o.getClass().getDeclaredMethod(m);
        mm.setAccessible(true);
        return mm.invoke(o);
    }

    @Test public void catalogHasAllCategories() {
        List<Catalog.Category> cats = Catalog.load(RuntimeEnvironment.getApplication());
        assertEquals(5, cats.size());
        for (Catalog.Category c : cats) {
            assertNotNull(Catalog.image(RuntimeEnvironment.getApplication(), "cat_" + c.id));
            for (Catalog.Item it : c.items) {
                assertNotNull(it.id, Catalog.image(RuntimeEnvironment.getApplication(), it.id));
            }
        }
    }

    @Test public void mainScreen() throws Exception {
        ActivityController<MainActivity> c = Robolectric.buildActivity(MainActivity.class).setup();
        shot(c.get(), "1_menu");
    }

    @Test public void learnScreenFlow() throws Exception {
        Intent i = new Intent(RuntimeEnvironment.getApplication(), LearnActivity.class).putExtra("cat", 0);
        ActivityController<LearnActivity> c = Robolectric.buildActivity(LearnActivity.class, i).setup();
        LearnActivity a = c.get();
        shot(a, "2_learn_cat");

        // to'g'ri javob → yulduzcha va keyingi rasm
        Method s = LearnActivity.class.getDeclaredMethod("success");
        s.setAccessible(true);
        s.invoke(a);
        ShadowLooper.idleMainLooper(200, java.util.concurrent.TimeUnit.MILLISECONDS);
        shot(a, "3_success");
        assertTrue(Catalog.learned(a).contains("pets_cat"));

        // ▶ tugmasi
        call(a, "goNext");
        shot(a, "4_next");

        Intent i2 = new Intent(RuntimeEnvironment.getApplication(), LearnActivity.class).putExtra("cat", 3);
        LearnActivity colors = Robolectric.buildActivity(LearnActivity.class, i2).setup().get();
        shot(colors, "5_colors");
        call(colors, "showFinish");
        shot(colors, "6_finish");
    }

    @Test public void matcherIsLenientForKids() {
        assertTrue(Matcher.matches(Arrays.asList("кошка"), "Кошка"));
        assertTrue(Matcher.matches(Arrays.asList("это кошечка"), "Кошка"));
        assertTrue(Matcher.matches(Arrays.asList("ежик"), "Ёжик"));
        assertTrue(Matcher.matches(Arrays.asList("красная"), "Красный"));
        assertTrue(Matcher.matches(Arrays.asList("лев"), "Лев"));
        assertTrue(Matcher.matches(Arrays.asList("собачка"), "Собака"));
        assertTrue(Matcher.matches(Arrays.asList("мячик"), "Мяч"));
        assertFalse(Matcher.matches(Arrays.asList("машина"), "Собака"));
        assertFalse(Matcher.matches(Arrays.asList("да"), "Лошадь"));
        assertFalse(Matcher.matches(null, "Кошка"));
    }
}
