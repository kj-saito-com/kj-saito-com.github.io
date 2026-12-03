package com.example.algo.day4;

import java.util.Objects;

/**
 * 演習2：HashMap を自分で作る。
 *
 * <p>中に配列 table を持ち、キーのハッシュ値から、入れる場所（添字）を計算する。
 * 同じ場所に集まった要素は、Node を next でつないで並べる（連結リスト）。
 * キーに null は使えない（NullPointerException を投げる）。値には null を入れてよい。
 *
 * @param <K> キーの型（equals と hashCode が正しく書かれていること）
 * @param <V> 値の型
 */
public class MyHashMap<K, V> {

    /** 最初の容量（配列の長さ） */
    private static final int INITIAL_CAPACITY = 16;

    /** 件数が「容量 × この値」を超えたら、容量を2倍にする */
    private static final double LOAD_FACTOR = 0.75;

    /** キーと値の組。同じ場所に入った次の組を next で指す（次がなければ null） */
    private static class Node<K, V> {
        final K key;
        V value;
        Node<K, V> next;

        Node(K key, V value, Node<K, V> next) {
            this.key = key;
            this.value = value;
            this.next = next;
        }
    }

    /** table[i] は、場所 i に入っている最初の Node。何も入っていなければ null */
    private Node<K, V>[] table = newTable(INITIAL_CAPACITY);

    /** 入っている組の数 */
    private int size;

    /** 入っている組の数を返す */
    public int size() {
        return size;
    }

    /** key に対応する値を返す。key がなければ null を返す。key が null なら NullPointerException */
    public V get(K key) {
        int index = indexFor(key, table.length);
        for (Node<K, V> node = table[index]; node != null; node = node.next) {
            if (node.key.equals(key)) {
                return node.value;
            }
        }
        return null;
    }

    /**
     * key と value の組を入れる。同じキーがすでにあれば、値だけを置き換える（件数は増えない）。
     * 置き換える前の値を返す。新しいキーなら null を返す。key が null なら NullPointerException
     */
    public V put(K key, V value) {
        int index = indexFor(key, table.length);
        for (Node<K, V> node = table[index]; node != null; node = node.next) {
            if (node.key.equals(key)) {
                V old = node.value;
                node.value = value;
                return old;
            }
        }
        // 新しい Node の next を今までの先頭にして、先頭を新しい Node に変える
        table[index] = new Node<>(key, value, table[index]);
        size++;
        if (size > table.length * LOAD_FACTOR) {
            resize();
        }
        return null;
    }

    /** 容量を2倍にする。新しい配列を作り、すべての Node の場所を計算し直して移す */
    private void resize() {
        Node<K, V>[] bigger = newTable(table.length * 2);
        for (Node<K, V> first : table) {
            Node<K, V> node = first;
            while (node != null) {
                // next を書き換える前に、元の並びの続きを取っておく
                Node<K, V> next = node.next;
                int index = indexFor(node.key, bigger.length);
                node.next = bigger[index];
                bigger[index] = node;
                node = next;
            }
        }
        table = bigger;
    }

    /** key を入れる場所（0〜capacity-1）を計算する（このメソッドは変更しない） */
    private static int indexFor(Object key, int capacity) {
        Objects.requireNonNull(key, "キーに null は使えません");
        // ハッシュ値は負の数のこともある。% だと余りも負になるので、floorMod を使う
        return Math.floorMod(key.hashCode(), capacity);
    }

    /** 今の容量（配列の長さ）。テストで使う */
    int capacity() {
        return table.length;
    }

    /** 長さ capacity の空の配列を作る（このメソッドは変更しない） */
    @SuppressWarnings("unchecked")
    private static <K, V> Node<K, V>[] newTable(int capacity) {
        return (Node<K, V>[]) new Node[capacity];
    }
}
