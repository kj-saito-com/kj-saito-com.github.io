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
        Node<K, V> node = root;
        while (node != null) {
            int result = key.compareTo(node.key);
            if (result == 0) {
                return node.value;
            }
            node = result < 0 ? node.left : node.right;
        }
        return null;    // 進んだ先にノードがない。key はない
    }

    /**
     * key と value の組を入れる。同じキーがすでにあれば、値だけを置き換える（件数は増えない）。
     * 置き換える前の値を返す。新しいキーなら null を返す。key が null なら NullPointerException
     */
    public V put(K key, V value) {
        Objects.requireNonNull(key, "キーに null は使えません");
        if (root == null) {
            root = new Node<>(key, value);
            size++;
            return null;
        }
        Node<K, V> node = root;
        while (true) {
            int result = key.compareTo(node.key);
            if (result == 0) {
                V old = node.value;
                node.value = value;
                return old;
            }
            Node<K, V> next = result < 0 ? node.left : node.right;
            if (next == null) {
                break;    // node の子に、空いている場所が見つかった
            }
            node = next;
        }
        if (key.compareTo(node.key) < 0) {
            node.left = new Node<>(key, value);
        } else {
            node.right = new Node<>(key, value);
        }
        size++;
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
        if (node == null) {
            return;                   // ノードがなければ戻る（終了条件）
        }
        addKeys(node.left, keys);     // 自分より小さいキーを、先に全部足す
        keys.add(node.key);           // 自分
        addKeys(node.right, keys);    // 自分より大きいキーを、あとから全部足す
    }
}
