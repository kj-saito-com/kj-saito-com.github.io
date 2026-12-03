package com.example.algo.day8;

import java.util.ArrayList;
import java.util.List;
import java.util.Objects;

/**
 * 演習2：キーの小さい順に並ぶ Map を、二分探索木で作る。
 *
 * <p>どのノードでも、left から下には自分より小さいキー、right から下には自分より大きいキーだけがある。
 * キーが同じかどうかは、equals ではなく compareTo が 0 になるかで決める。
 * キーに null は使えない（NullPointerException を投げる）。値には null を入れてよい。
 *
 * @param <K> キーの型（compareTo で大小を比べられること）
 * @param <V> 値の型
 */
public class MyTreeMap<K extends Comparable<K>, V> {

    /** キーと値の組。子がなければ、left・right は null */
    private static class Node<K, V> {
        final K key;
        V value;
        Node<K, V> left;
        Node<K, V> right;

        Node(K key, V value) {
            this.key = key;
            this.value = value;
        }
    }

    /** 一番上のノード（根）。1件も入っていなければ null */
    private Node<K, V> root;

    /** 入っている組の数 */
    private int size;

    /** 入っている組の数を返す */
    public int size() {
        return size;
    }

    /** key に対応する値を返す。key がなければ null を返す。key が null なら NullPointerException */
    public V get(K key) {
        Objects.requireNonNull(key, "キーに null は使えません");
        // TODO: 演習2-1 ここを書く。
        //       1. 根（root）から始める
        //       2. key.compareTo(今のノードのキー) が 0 なら、そのノードの値を返す
        //       3. 負なら left へ、正なら right へ進む
        //       4. 進んだ先が null なら、key はないので null を返す
        return null;
    }

    /**
     * key と value の組を入れる。同じキーがすでにあれば、値だけを置き換える（件数は増えない）。
     * 置き換える前の値を返す。新しいキーなら null を返す。key が null なら NullPointerException
     */
    public V put(K key, V value) {
        Objects.requireNonNull(key, "キーに null は使えません");
        // TODO: 演習2-1 ここを書く。
        //       1. 根がなければ、新しいノードを根にする
        //       2. get と同じように進み、同じキーがあれば、値を置き換えて、前の値を返す
        //       3. 進みたいほうの子が null なら、そこに新しいノードをつなぐ
        //       4. 新しいノードを作ったときは、size を1増やし、null を返す
        return null;
    }

    /** すべてのキーを、小さい順に並べた新しいリストで返す（このメソッドは変更しない） */
    public List<K> keys() {
        List<K> keys = new ArrayList<>(size);
        addKeys(root, keys);
        return keys;
    }

    /** node と、その下にあるすべてのキーを、小さい順に keys の末尾へ足す。node が null なら何もしない */
    private void addKeys(Node<K, V> node, List<K> keys) {
        // TODO: 演習2-2 ここを再帰で書く。
        //       小さい順になるように、「left から下の全部」「自分」「right から下の全部」の順に足す
    }
}
