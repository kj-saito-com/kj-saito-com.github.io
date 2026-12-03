package com.example.algo.day4;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.IntFunction;

import com.example.algo.day1.DoublingRunner;

/**
 * 演習4：hashCode がばらけるキーと、いつも同じ値になるキーで、「HashMap に n 件入れる」時間を測る。
 * Day 1 で使った DoublingRunner を使う。右クリック →「実行」→「Java アプリケーション」で実行する。
 */
public class Exercise4Main {

    /** hashCode がばらけるキー（変更しない） */
    record GoodKey(int id) {
        @Override
        public int hashCode() {
            return Integer.hashCode(id);
        }
    }

    /** hashCode がいつも同じ値になるキー。equals は正しい（変更しない） */
    record BadKey(int id) {
        @Override
        public int hashCode() {
            return 1;
        }
    }

    public static void main(String[] args) {
        // GoodKey：100,000件から 1,600,000件まで、5段階で測る（速いので件数を多くする）
        DoublingRunner.run("hashCode がばらけるキーを n 件入れる", 100_000, 5, n -> {
            List<GoodKey> keys = keys(n, GoodKey::new);
            return () -> putAll(keys);
        });

        // BadKey：1,000件から 8,000件まで、4段階で測る
        DoublingRunner.run("hashCode がいつも同じキーを n 件入れる", 1_000, 4, n -> {
            List<BadKey> keys = keys(n, BadKey::new);
            return () -> putAll(keys);
        });
    }

    /** 空の HashMap に、keys を全部入れる（このメソッドは変更しない） */
    static <K> Map<K, Integer> putAll(List<K> keys) {
        Map<K, Integer> map = new HashMap<>();
        for (K key : keys) {
            map.put(key, 1);
        }
        return map;
    }

    /** 0〜n-1 の番号から、キーを n 個作る（このメソッドは変更しない） */
    static <K> List<K> keys(int n, IntFunction<K> newKey) {
        List<K> keys = new ArrayList<>(n);
        for (int i = 0; i < n; i++) {
            keys.add(newKey.apply(i));
        }
        return keys;
    }
}
