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
        // TODO: 演習2-1 ここを書く。
        //       1. index が 0〜size の範囲か確かめる（範囲外なら IndexOutOfBoundsException を投げる）
        //       2. 容量が足りなければ grow() を呼ぶ
        //       3. index 番目から後ろを、1つずつ後ろにずらす（どちらの端からずらすと、上書きで消えないか考える）
        //       4. index 番目に element を入れ、size を1増やす
    }

    /**
     * index 番目の要素を取り除いて返す。index 番目より後ろの要素は、1つずつ前にずれる。
     * 範囲外なら IndexOutOfBoundsException。
     */
    public E remove(int index) {
        // TODO: 演習2-1 ここを書く。
        //       1. checkIndex(index) で範囲を確かめる
        //       2. 返す要素を取っておく
        //       3. index+1 番目から後ろを、1つずつ前にずらす
        //       4. 最後の要素があった場所を null にし（使わない参照を残さないため）、size を1減らす
        return null;
    }

    /** 今の容量（配列の長さ）。テストで使う */
    int capacity() {
        return elements.length;
    }

    /** 容量を増やす。新しい配列を作り、今の要素をコピーする */
    private void grow() {
        // TODO: 演習2-2 容量の増やし方を直す。
        //       今は「10個ずつ」増やしている。これでも結果は正しいが、件数が多いと遅い。
        //       java.util.ArrayList と同じように「今の容量の約1.5倍」にする。
        int newCapacity = elements.length + 10;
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
