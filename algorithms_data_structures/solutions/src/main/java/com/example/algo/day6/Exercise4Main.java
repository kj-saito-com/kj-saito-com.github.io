package com.example.algo.day6;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Random;

import com.example.algo.day1.DoublingRunner;

/**
 * 演習4：商品コードの順に並んだ n 件の一覧から、n 回探す時間を、線形探索と二分探索で測る。
 * 演習2ができてから実行する。右クリック →「実行」→「Java アプリケーション」で実行する。
 */
public class Exercise4Main {

    /** 見つかった件数。結果をどこにも使わないと、探す処理そのものが省かれることがあるので、ここに入れる（変更しない） */
    static volatile int found;

    public static void main(String[] args) {
        ProductFinder finder = new ProductFinder();

        // 線形探索（indexOfSlow）：1,000件から 8,000件まで、4段階で測る
        DoublingRunner.run("線形探索で、n 件から n 回探す", 1_000, 4, n -> {
            List<Product> products = products(n);
            List<String> codes = shuffledCodes(products);
            return () -> {
                int count = 0;
                for (String code : codes) {
                    if (finder.indexOfSlow(products, code) >= 0) {
                        count++;
                    }
                }
                found = count;
            };
        });

        // 二分探索（indexOf）：速いので、8,000件から 256,000件まで、6段階で測る
        DoublingRunner.run("二分探索で、n 件から n 回探す", 8_000, 6, n -> {
            List<Product> products = products(n);
            List<String> codes = shuffledCodes(products);
            return () -> {
                int count = 0;
                for (String code : codes) {
                    if (finder.indexOf(products, code) >= 0) {
                        count++;
                    }
                }
                found = count;
            };
        });
    }

    /** 商品コードの順に並んだ商品を n 件作る（このメソッドは変更しない） */
    static List<Product> products(int n) {
        List<Product> products = new ArrayList<>(n);
        for (int i = 0; i < n; i++) {
            products.add(new Product(String.format("P-%07d", i), "商品" + i, 100));
        }
        return products;
    }

    /** 探す商品コードの一覧。全部の商品コードを、ばらばらの順に並べたもの（このメソッドは変更しない） */
    static List<String> shuffledCodes(List<Product> products) {
        List<String> codes = new ArrayList<>(products.size());
        for (Product product : products) {
            codes.add(product.code());
        }
        // 乱数の種を固定しているので、何度実行しても同じ順になる
        Collections.shuffle(codes, new Random(1));
        return codes;
    }
}
