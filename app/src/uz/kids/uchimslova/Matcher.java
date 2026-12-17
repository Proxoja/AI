package uz.kids.uchimslova;

import java.util.List;
import java.util.Locale;

/**
 * Сравнивает то, что сказал ребёнок, с нужным словом.
 * Малыши говорят неточно, поэтому сравнение мягкое:
 * засчитываются похожие слова и уменьшительные формы («кошечка», «красная»).
 */
final class Matcher {
    static String norm(String s) {
        s = s.toLowerCase(new Locale("ru")).replace('ё', 'е');
        StringBuilder b = new StringBuilder();
        for (char c : s.toCharArray()) b.append(Character.isLetter(c) ? c : ' ');
        return b.toString().trim().replaceAll("\\s+", " ");
    }

    static boolean matches(List<String> heard, String target) {
        String t = norm(target);
        if (t.isEmpty() || heard == null) return false;
        for (String h : heard) {
            String n = norm(h);
            if (n.contains(t)) return true;
            for (String w : n.split(" ")) {
                if (w.isEmpty()) continue;
                if (similarity(w, t) >= 0.6) return true;
                // общий корень: первые 3 буквы для длинных слов («кошка» → «кошечка»)
                if (t.length() >= 5 && w.length() >= 4 && w.startsWith(t.substring(0, 3))) return true;
                if (t.length() == 4 && w.length() >= 4 && w.startsWith(t.substring(0, 3))) return true;
            }
        }
        return false;
    }

    static double similarity(String a, String b) {
        int max = Math.max(a.length(), b.length());
        if (max == 0) return 1;
        return 1.0 - (double) levenshtein(a, b) / max;
    }

    static int levenshtein(String a, String b) {
        int[] prev = new int[b.length() + 1], cur = new int[b.length() + 1];
        for (int j = 0; j <= b.length(); j++) prev[j] = j;
        for (int i = 1; i <= a.length(); i++) {
            cur[0] = i;
            for (int j = 1; j <= b.length(); j++) {
                int cost = a.charAt(i - 1) == b.charAt(j - 1) ? 0 : 1;
                cur[j] = Math.min(Math.min(cur[j - 1] + 1, prev[j] + 1), prev[j - 1] + cost);
            }
            int[] t = prev; prev = cur; cur = t;
        }
        return prev[b.length()];
    }

    private Matcher() {}
}
