package com.example.algo.day6;

import java.util.AbstractList;
import java.util.List;
import java.util.RandomAccess;

/**
 * get が呼ばれた回数を数えるリスト。演習2・演習3のテストで使う（このファイルは変更しない）。
 * 読むだけのリストで、書き換えようとすると UnsupportedOperationException になる。
 * get の回数が上限を超えたら、テストを失敗させる（止まらない二分探索でも、テストが終わるように）。
 */
class CountingList<E> extends AbstractList<E> implements RandomAccess {

    private final List<E> source;
    private final int limit;
    private int count;

    CountingList(List<E> source, int limit) {
        this.source = source;
        this.limit = limit;
    }

    @Override
    public E get(int index) {
        count++;
        if (count > limit) {
            throw new AssertionError(source.size() + "件の一覧で、get が " + limit + " 回を超えました。"
                    + "1件ずつ順に見ていないか、1回比べるごとに、探す範囲が必ず小さくなっているかを見直してください");
        }
        return source.get(index);
    }

    @Override
    public int size() {
        return source.size();
    }
}
