package com.example.algo.day2;

/**
 * 演習2：ArrayList を自分で作る。
 *
 * <p>中に配列 elements を持ち、前から size 個だけを使う。配列の長さ（容量）は size より大きくてよい。
 * 容量が足りなくなったら、もっと大きい配列を作って中身をコピーする（grow）。
 *
 * @param <E> 入れる要素の型
 */
public class MyArrayList<E> {

    /** 最初の容量 */
    private static final int INITIAL_CAPACITY = 10;

    /** 要素を入れておく配列。前から size 個が使われている */
    private Object[] elements = new Object[INITIAL_CAPACITY];

    /** 入っている要素の数 */
    private int size;

    /** 入っている要素の数を返す */
    public int size() {
        return size;
    }

    /** index 番目の要素を返す。範囲外なら IndexOutOfBoundsException（このメソッドは変更しない） */
    @SuppressWarnings("unchecked")
    public E get(int index) {
        checkIndex(index);
        return (E) elements[index];
    }

    /** 末尾に足す（このメソッドは変更しない） */
    public void add(E element) {
        if (size == elements.length) {
            grow();
        }
        elements[size] = element;
        size++;
    }

    /**
     * index 番目に足す。index 番目から後ろの要素は、1つずつ後ろにずれる。
     * index は 0〜size（size なら末尾に足す）。範囲外なら IndexOutOfBoundsException。
     */
    public void add(int index, E element) {
        if (index < 0 || index > size) {
            throw new IndexOutOfBoundsException("index: " + index + ", size: " + size);
        }
        if (size == elements.length) {
            grow();
        }
        // 後ろの端からずらす。前からずらすと、まだ動かしていない要素を上書きしてしまう
        for (int i = size; i > index; i--) {
            elements[i] = elements[i - 1];
        }
        elements[index] = element;
        size++;
    }

    /**
     * index 番目の要素を取り除いて返す。index 番目より後ろの要素は、1つずつ前にずれる。
     * 範囲外なら IndexOutOfBoundsException。
     */
    @SuppressWarnings("unchecked")
    public E remove(int index) {
        checkIndex(index);
        E removed = (E) elements[index];
        // 前の端からずらす（index+1 番目を index 番目へ、…）
        for (int i = index; i < size - 1; i++) {
            elements[i] = elements[i + 1];
        }
        elements[size - 1] = null;
        size--;
        return removed;
    }

    /** 今の容量（配列の長さ）。テストで使う */
    int capacity() {
        return elements.length;
    }

    /** 容量を増やす。新しい配列を作り、今の要素をコピーする */
    private void grow() {
        // 今の容量の約1.5倍にする（elements.length >> 1 は「半分」）。コピーの回数が、ならすと1件あたり一定になる
        int newCapacity = elements.length + (elements.length >> 1);
        Object[] bigger = new Object[newCapacity];
        for (int i = 0; i < size; i++) {
            bigger[i] = elements[i];
        }
        elements = bigger;
    }

    private void checkIndex(int index) {
        if (index < 0 || index >= size) {
            throw new IndexOutOfBoundsException("index: " + index + ", size: " + size);
        }
    }
}
