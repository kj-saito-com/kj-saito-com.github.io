package com.example.algo.day2;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;

import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習2のテスト（このファイルは変更しない）。
 * 右クリック →「実行」→「JUnit テスト」で実行し、すべて緑になれば完成。
 */
class MyArrayListTest {

    /** list の中身を、java.util.List にして返す（比べやすくするため） */
    private static <E> List<E> toList(MyArrayList<E> list) {
        List<E> result = new ArrayList<>();
        for (int i = 0; i < list.size(); i++) {
            result.add(list.get(i));
        }
        return result;
    }

    private static MyArrayList<String> listOf(String... values) {
        MyArrayList<String> list = new MyArrayList<>();
        for (String v : values) {
            list.add(v);
        }
        return list;
    }

    @Test
    @DisplayName("末尾に足した要素を、番号で取り出せる")
    void addAndGet() {
        MyArrayList<String> list = listOf("a", "b", "c");
        assertEquals(3, list.size());
        assertEquals(List.of("a", "b", "c"), toList(list));
    }

    @Test
    @DisplayName("最初の容量（10）を超えて足しても、すべて取り出せる")
    void growsBeyondInitialCapacity() {
        MyArrayList<Integer> list = new MyArrayList<>();
        for (int i = 0; i < 25; i++) {
            list.add(i);
        }
        assertEquals(25, list.size());
        for (int i = 0; i < 25; i++) {
            assertEquals(i, list.get(i));
        }
    }

    @Test
    @DisplayName("範囲外の番号で get すると IndexOutOfBoundsException")
    void getOutOfRange() {
        MyArrayList<String> list = listOf("a");
        assertThrows(IndexOutOfBoundsException.class, () -> list.get(1));
        assertThrows(IndexOutOfBoundsException.class, () -> list.get(-1));
    }

    @Test
    @DisplayName("add(index, x)：先頭・途中・末尾に足すと、後ろがずれる")
    void addAtIndex() {
        MyArrayList<String> list = listOf("b", "d");
        list.add(0, "a");
        list.add(2, "c");
        list.add(4, "e");
        assertEquals(List.of("a", "b", "c", "d", "e"), toList(list));
    }

    @Test
    @DisplayName("add(index, x)：容量がいっぱいのときも足せる")
    void addAtIndexWhenFull() {
        MyArrayList<Integer> list = new MyArrayList<>();
        for (int i = 1; i <= 10; i++) {
            list.add(i);
        }
        list.add(0, 0);
        assertEquals(11, list.size());
        assertEquals(List.of(0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10), toList(list));
    }

    @Test
    @DisplayName("add(index, x)：範囲外の番号なら IndexOutOfBoundsException")
    void addAtIndexOutOfRange() {
        MyArrayList<String> list = listOf("a");
        assertThrows(IndexOutOfBoundsException.class, () -> list.add(2, "x"));
        assertThrows(IndexOutOfBoundsException.class, () -> list.add(-1, "x"));
    }

    @Test
    @DisplayName("remove(index)：取り除いた要素を返し、後ろが前にずれる")
    void remove() {
        MyArrayList<String> list = listOf("a", "b", "c", "d");
        assertEquals("b", list.remove(1));
        assertEquals("a", list.remove(0));
        assertEquals("d", list.remove(1));
        assertEquals(List.of("c"), toList(list));
    }

    @Test
    @DisplayName("remove(index)：範囲外の番号なら IndexOutOfBoundsException")
    void removeOutOfRange() {
        MyArrayList<String> list = listOf("a");
        assertThrows(IndexOutOfBoundsException.class, () -> list.remove(1));
        assertThrows(IndexOutOfBoundsException.class, () -> list.remove(-1));
    }

    @Test
    @DisplayName("足す・途中に足す・取り除くを2,000回まぜても、java.util.ArrayList と同じ結果になる")
    void sameAsArrayList() {
        Random random = new Random(2);
        MyArrayList<Integer> mine = new MyArrayList<>();
        List<Integer> expected = new ArrayList<>();
        for (int k = 0; k < 2_000; k++) {
            int op = random.nextInt(3);
            if (op == 0 || expected.isEmpty()) {
                mine.add(k);
                expected.add(k);
            } else if (op == 1) {
                int index = random.nextInt(expected.size() + 1);
                mine.add(index, k);
                expected.add(index, k);
            } else {
                int index = random.nextInt(expected.size());
                assertEquals(expected.remove(index), mine.remove(index));
            }
        }
        assertEquals(expected, toList(mine));
    }

    @Test
    @DisplayName("容量は 10 → 15 → 22 → 33 と、約1.5倍ずつ増える")
    void growsByHalf() {
        MyArrayList<Integer> list = new MyArrayList<>();
        List<Integer> capacities = new ArrayList<>();
        capacities.add(list.capacity());
        for (int i = 0; i < 34; i++) {
            list.add(i);
            if (list.capacity() != capacities.get(capacities.size() - 1)) {
                capacities.add(list.capacity());
            }
        }
        // 「今の容量 ＋ 今の容量の半分（切り捨て）」で増える
        assertEquals(List.of(10, 15, 22, 33, 49), capacities,
                "容量の増え方が違います。今の容量の約1.5倍（elements.length + (elements.length >> 1)）にしてください。>> は + より後に計算されるので、括弧が必要です");
    }

    @Test
    @DisplayName("末尾に100万件足しても1秒以内に終わる")
    void fastEnough() {
        assertTimeoutPreemptively(Duration.ofSeconds(1), () -> {
            MyArrayList<Integer> list = new MyArrayList<>();
            for (int i = 0; i < 1_000_000; i++) {
                list.add(i);
            }
        }, "1秒以内に終わりませんでした。容量を増やすたびに、何件ぶんのコピーが起きているか見直してください");
    }
}
