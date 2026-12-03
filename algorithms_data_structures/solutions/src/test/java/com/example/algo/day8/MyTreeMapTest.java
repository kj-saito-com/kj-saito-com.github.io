package com.example.algo.day8;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.math.BigDecimal;
import java.time.Duration;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.TreeMap;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習2のテスト（このファイルは変更しない）。
 */
class MyTreeMapTest {

    /** compareTo が呼ばれた回数を数えるキー */
    private record CountingKey(int value, int[] count) implements Comparable<CountingKey> {
        @Override
        public int compareTo(CountingKey other) {
            count[0]++;
            return Integer.compare(value, other.value);
        }
    }

    /** from 以上 to 未満のキーを、真ん中から先に入れる（釣り合った木になる） */
    private static void putBalanced(MyTreeMap<CountingKey, Integer> map, int from, int to, int[] count) {
        if (from >= to) {
            return;
        }
        int mid = from + (to - from) / 2;
        map.put(new CountingKey(mid, count), mid);
        putBalanced(map, from, mid, count);
        putBalanced(map, mid + 1, to, count);
    }

    @Test
    @DisplayName("入れた値を、キーで引ける")
    void putAndGet() {
        MyTreeMap<String, Integer> map = new MyTreeMap<>();
        for (String key : List.of("P050", "P030", "P070", "P020", "P040", "P060", "P080")) {
            assertNull(map.put(key, Integer.valueOf(key.substring(1))), "新しいキーなら null を返します");
        }
        assertEquals(7, map.size());
        for (int i = 20; i <= 80; i += 10) {
            assertEquals(i, map.get("P0" + i));
        }
    }

    @Test
    @DisplayName("ないキーで引くと null を返す")
    void getMissing() {
        MyTreeMap<String, Integer> map = new MyTreeMap<>();
        assertNull(map.get("P001"));
        map.put("P050", 50);
        map.put("P030", 30);
        assertNull(map.get("P001"));
        assertNull(map.get("P040"));
        assertNull(map.get("P999"));
    }

    @Test
    @DisplayName("同じキーで put すると、値だけが置き換わり、前の値を返す")
    void replace() {
        MyTreeMap<String, Integer> map = new MyTreeMap<>();
        map.put("P050", 50);
        map.put("P030", 30);
        map.put("P070", 70);
        assertEquals(50, map.put("P050", 500), "根のキーでも、前の値を返します");
        assertEquals(30, map.put("P030", 300));
        assertEquals(70, map.put("P070", 700));
        assertEquals(3, map.size(), "同じキーなら、件数は増えません");
        assertEquals(500, map.get("P050"));
        assertEquals(300, map.get("P030"));
        assertEquals(700, map.get("P070"));
    }

    @Test
    @DisplayName("equals が false でも、compareTo が 0 なら同じキーとみなす")
    void sameKeyByCompareTo() {
        // 1.0 と 1.00 は、equals では違うが、compareTo では 0 になる
        BigDecimal key = new BigDecimal("1.0");
        BigDecimal sameOrder = new BigDecimal("1.00");
        MyTreeMap<BigDecimal, String> map = new MyTreeMap<>();
        map.put(key, "a");
        assertEquals("a", map.get(sameOrder));
        assertEquals("a", map.put(sameOrder, "b"));
        assertEquals(1, map.size());
        assertEquals("b", map.get(key));
    }

    @Test
    @DisplayName("値には null を入れられる")
    void nullValue() {
        MyTreeMap<String, Integer> map = new MyTreeMap<>();
        map.put("P001", null);
        assertEquals(1, map.size());
        assertNull(map.get("P001"));
        assertNull(map.put("P001", 100));
        assertEquals(1, map.size());
        assertEquals(100, map.get("P001"));
    }

    @Test
    @DisplayName("キーに null は使えない（NullPointerException）")
    void rejectsNullKey() {
        MyTreeMap<String, Integer> map = new MyTreeMap<>();
        assertThrows(NullPointerException.class, () -> map.put(null, 1));
        assertThrows(NullPointerException.class, () -> map.get(null));
        assertEquals(0, map.size());
    }

    @Test
    @DisplayName("入れる・引くを20,000回まぜても、java.util.TreeMap と同じ結果になる")
    void sameAsTreeMap() {
        Random random = new Random(8);
        MyTreeMap<Integer, Integer> mine = new MyTreeMap<>();
        Map<Integer, Integer> expected = new TreeMap<>();
        for (int i = 0; i < 20_000; i++) {
            int key = random.nextInt(4_000) - 2_000;
            if (random.nextInt(2) == 0) {
                assertEquals(expected.put(key, i), mine.put(key, i));
            } else {
                assertEquals(expected.get(key), mine.get(key));
            }
        }
        assertEquals(expected.size(), mine.size());
    }

    @Test
    @DisplayName("釣り合った木に1,023件入っていれば、compareTo は30回以内で引ける")
    void fewCompares() {
        int[] count = {0};
        MyTreeMap<CountingKey, Integer> map = new MyTreeMap<>();
        putBalanced(map, 0, 1_023, count);
        for (int i = 0; i < 1_023; i++) {
            count[0] = 0;
            assertEquals(i, map.get(new CountingKey(i, count)));
            assertTrue(count[0] <= 30, "キー " + i + " を引くのに、compareTo を " + count[0] + " 回呼びました。"
                    + "比べた結果で、left か right の片方だけに進みます");
        }
    }

    @Test
    @DisplayName("小さい順に100件入れると、最後のキーを引くのに、100件すべてと比べる（釣り合いを保つ工夫は入れない）")
    void skewedWhenSorted() {
        int[] count = {0};
        MyTreeMap<CountingKey, Integer> map = new MyTreeMap<>();
        for (int i = 0; i < 100; i++) {
            map.put(new CountingKey(i, count), i);
        }
        count[0] = 0;
        assertEquals(99, map.get(new CountingKey(99, count)));
        assertTrue(count[0] >= 100, "compareTo を " + count[0] + " 回しか呼んでいません。"
                + "java.util.TreeMap などに任せずに、Node をつないで木を作ります");
    }

    @Test
    @DisplayName("ばらばらの順に20万件を入れて全部引いても、3秒以内に終わる")
    void fastEnough() {
        int n = 200_000;
        List<Integer> keys = new ArrayList<>();
        for (int i = 0; i < n; i++) {
            keys.add(i);
        }
        Collections.shuffle(keys, new Random(1));
        int found = assertTimeoutPreemptively(Duration.ofSeconds(3), () -> {
            MyTreeMap<Integer, Integer> map = new MyTreeMap<>();
            for (Integer key : keys) {
                map.put(key, key);
            }
            int count = 0;
            for (Integer key : keys) {
                if (key.equals(map.get(key))) {
                    count++;
                }
            }
            return count;
        }, "3秒以内に終わりませんでした。1回比べるごとに、left か right の片方だけに進んでいるか見直してください");
        assertEquals(n, found, "入れた20万件を、すべて引けていません");
    }

    @Test
    @DisplayName("keys：すべてのキーが、小さい順に並ぶ")
    void keysInOrder() {
        MyTreeMap<Integer, String> map = new MyTreeMap<>();
        for (int key : new int[] {50, 30, 70, 20, 40, 60, 80, 35}) {
            map.put(key, "v" + key);
        }
        assertEquals(List.of(20, 30, 35, 40, 50, 60, 70, 80), map.keys());
        // もう一度呼んでも、同じ結果になる
        assertEquals(List.of(20, 30, 35, 40, 50, 60, 70, 80), map.keys());
    }

    @Test
    @DisplayName("keys：compareTo を呼ばずに並ぶ（木をたどる順番だけで並べる）")
    void keysWithoutCompare() {
        int[] count = {0};
        MyTreeMap<CountingKey, Integer> map = new MyTreeMap<>();
        putBalanced(map, 0, 100, count);
        count[0] = 0;
        List<CountingKey> keys = map.keys();
        assertEquals(100, keys.size());
        for (int i = 0; i < 100; i++) {
            assertEquals(i, keys.get(i).value());
        }
        assertEquals(0, count[0], "集めてから sort で並べ替えずに、木をたどる順番で並べます");
    }

    @Test
    @DisplayName("keys：1件も入っていなければ、0件のリストを返す")
    void keysEmpty() {
        assertEquals(List.of(), new MyTreeMap<Integer, String>().keys());
    }
}
