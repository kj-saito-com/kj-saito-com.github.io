package com.example.algo.day4;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;

import java.time.Duration;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習2のテスト（このファイルは変更しない）。
 * 右クリック →「実行」→「JUnit テスト」で実行し、すべて緑になれば完成。
 */
class MyHashMapTest {

    @Test
    @DisplayName("入れた値を、キーで引ける")
    void putAndGet() {
        MyHashMap<String, Integer> map = new MyHashMap<>();
        map.put("P001", 100);
        map.put("P002", 200);
        assertEquals(2, map.size());
        assertEquals(100, map.get("P001"));
        assertEquals(200, map.get("P002"));
    }

    @Test
    @DisplayName("ないキーで引くと null を返す")
    void getMissing() {
        MyHashMap<String, Integer> map = new MyHashMap<>();
        assertNull(map.get("P001"));
        map.put("P001", 100);
        assertNull(map.get("P999"));
    }

    @Test
    @DisplayName("同じキーで put すると、値だけが置き換わり、前の値を返す")
    void replace() {
        MyHashMap<String, Integer> map = new MyHashMap<>();
        assertNull(map.put("P001", 100), "新しいキーなら null を返します");
        // new String(…) で、文字は同じだが別のインスタンスのキーを作る
        assertEquals(100, map.put(new String("P001"), 150), "キーは == ではなく equals で比べ、前の値を返します");
        assertEquals(1, map.size(), "同じキーなら、件数は増えません");
        assertEquals(150, map.get("P001"));
    }

    @Test
    @DisplayName("ハッシュ値が同じでも、別のキーなら両方とも引ける（衝突）")
    void collision() {
        // "Aa" と "BB" は、文字列は違うが hashCode はどちらも 2112
        assertEquals("Aa".hashCode(), "BB".hashCode());
        MyHashMap<String, Integer> map = new MyHashMap<>();
        map.put("Aa", 1);
        map.put("BB", 2);
        assertEquals(2, map.size());
        assertEquals(1, map.get("Aa"));
        assertEquals(2, map.get("BB"));
        // つないだ並びの、どちらの Node の値も置き換えられる
        assertEquals(1, map.put("Aa", 10));
        assertEquals(2, map.put("BB", 20));
        assertEquals(2, map.size());
        assertEquals(10, map.get("Aa"));
        assertEquals(20, map.get("BB"));
    }

    @Test
    @DisplayName("ハッシュ値が負の数になるキーも使える")
    void negativeHash() {
        MyHashMap<Integer, String> map = new MyHashMap<>();
        map.put(-5, "a");
        map.put(Integer.MIN_VALUE, "b");
        assertEquals("a", map.get(-5));
        assertEquals("b", map.get(Integer.MIN_VALUE));
    }

    @Test
    @DisplayName("値には null を入れられる")
    void nullValue() {
        MyHashMap<String, Integer> map = new MyHashMap<>();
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
        MyHashMap<String, Integer> map = new MyHashMap<>();
        assertThrows(NullPointerException.class, () -> map.put(null, 1));
        assertThrows(NullPointerException.class, () -> map.get(null));
        assertEquals(0, map.size());
    }

    @Test
    @DisplayName("入れる・引くを20,000回まぜても、java.util.HashMap と同じ結果になる")
    void sameAsHashMap() {
        Random random = new Random(4);
        MyHashMap<Integer, Integer> mine = new MyHashMap<>();
        Map<Integer, Integer> expected = new HashMap<>();
        for (int k = 0; k < 20_000; k++) {
            int key = random.nextInt(4_000) - 2_000;
            if (random.nextInt(2) == 0) {
                assertEquals(expected.put(key, k), mine.put(key, k));
            } else {
                assertEquals(expected.get(key), mine.get(key));
            }
        }
        assertEquals(expected.size(), mine.size());
        for (int key = -2_000; key < 2_000; key++) {
            assertEquals(expected.get(key), mine.get(key));
        }
    }

    @Test
    @DisplayName("件数が容量の0.75倍を超えると、容量が 16 → 32 → 64 → 128 と2倍になる")
    void doublesCapacity() {
        MyHashMap<Integer, Integer> map = new MyHashMap<>();
        // 容量が変わったときの「件数:容量」を記録する
        List<String> changes = new ArrayList<>();
        int before = map.capacity();
        assertEquals(16, before);
        for (int i = 0; i < 50; i++) {
            map.put(i, i);
            assertEquals(i + 1, map.size());
            if (map.capacity() != before) {
                before = map.capacity();
                changes.add(map.size() + ":" + before);
            }
            // 同じキーの置き換えでは、件数も容量も変わらない
            map.put(i, i);
            assertEquals(i + 1, map.size(), "同じキーなら、件数は増えません");
            assertEquals(before, map.capacity(), "容量を増やすのは、新しいキーを入れて件数が増えたときだけです");
        }
        assertEquals(List.of("13:32", "25:64", "49:128"), changes,
                "容量の増え方が違います。put で件数を増やしたあと、size > table.length * LOAD_FACTOR なら resize() を呼び、容量を2倍にしてください");
    }

    @Test
    @DisplayName("20万件を入れて全部引いても、1秒以内に終わる")
    void fastEnough() {
        int n = 200_000;
        int[] found = {0};
        assertTimeoutPreemptively(Duration.ofSeconds(1), () -> {
            MyHashMap<Integer, Integer> map = new MyHashMap<>();
            for (int i = 0; i < n; i++) {
                map.put(i, i);
            }
            for (int i = 0; i < n; i++) {
                Integer value = map.get(i);
                if (value != null && value == i) {
                    found[0]++;
                }
            }
        }, "1秒以内に終わりませんでした。件数が増えたとき、1つの場所に何件の Node がつながるか見直してください");
        assertEquals(n, found[0], "入れた20万件を、すべて引けていません");
    }
}
