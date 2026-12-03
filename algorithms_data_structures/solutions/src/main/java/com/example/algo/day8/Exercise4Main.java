package com.example.algo.day8;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Random;
import java.util.TreeMap;

import com.example.algo.day1.DoublingRunner;

/**
 * 演習4：n 件のキーを、ばらばらの順と小さい順に入れて、二分探索木と TreeMap の時間を測る。
 * MyTreeMapTest が全件通ってから実行する。右クリック →「実行」→「Java アプリケーション」で実行する。
 */
public class Exercise4Main {

    /** 入った件数。結果をどこにも使わないと、入れる処理そのものが省かれることがあるので、ここに入れる（変更しない） */
    static volatile int result;

    public static void main(String[] args) {
        // ばらばらの順に MyTreeMap へ入れる：8,000件から 256,000件まで、6段階で測る
        DoublingRunner.run("MyTreeMap に、ばらばらの順で n 件入れる", 8_000, 6, n -> {
            List<Integer> keys = shuffledKeys(n);
            return () -> {
                MyTreeMap<Integer, Integer> map = new MyTreeMap<>();
                for (Integer key : keys) {
                    map.put(key, key);
                }
                result = map.size();
            };
        });

        // 小さい順に MyTreeMap へ入れる：遅いので、1,000件から 8,000件まで、4段階で測る
        DoublingRunner.run("MyTreeMap に、小さい順で n 件入れる", 1_000, 4, n -> {
            List<Integer> keys = sortedKeys(n);
            return () -> {
                MyTreeMap<Integer, Integer> map = new MyTreeMap<>();
                for (Integer key : keys) {
                    map.put(key, key);
                }
                result = map.size();
            };
        });

        // 小さい順に TreeMap へ入れる：8,000件から 256,000件まで、6段階で測る
        DoublingRunner.run("TreeMap に、小さい順で n 件入れる", 8_000, 6, n -> {
            List<Integer> keys = sortedKeys(n);
            return () -> {
                TreeMap<Integer, Integer> map = new TreeMap<>();
                for (Integer key : keys) {
                    map.put(key, key);
                }
                result = map.size();
            };
        });
    }

    /** 0 から n-1 までのキーを、小さい順に並べたリスト（このメソッドは変更しない） */
    static List<Integer> sortedKeys(int n) {
        List<Integer> keys = new ArrayList<>(n);
        for (int i = 0; i < n; i++) {
            keys.add(i);
        }
        return keys;
    }

    /** 0 から n-1 までのキーを、ばらばらの順に並べたリスト（このメソッドは変更しない） */
    static List<Integer> shuffledKeys(int n) {
        List<Integer> keys = sortedKeys(n);
        // 乱数の種を固定しているので、何度実行しても同じ順になる
        Collections.shuffle(keys, new Random(1));
        return keys;
    }
}
