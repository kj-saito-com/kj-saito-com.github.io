package com.example.objmem.day8;

import java.lang.management.ManagementFactory;
import java.util.List;

/**
 * 演習1：使えるメモリを小さくして、検索を続ける（このファイルは変更しない）。
 * 実行するときに、VM 引数に -Xmx16m -XX:+UseSerialGC を付ける（付け方は、問題ページの2節「動かす」にある）。
 */
public class MemoryMain {

    private static final ProductSearch SEARCH = new ProductSearch(new ProductDao());   // アプリに1つ

    public static void main(String[] args) {
        List<String> vmArguments = ManagementFactory.getRuntimeMXBean().getInputArguments();
        if (!vmArguments.containsAll(List.of("-Xmx16m", "-XX:+UseSerialGC"))) {
            System.out.println("VM 引数に -Xmx16m -XX:+UseSerialGC を付けて、実行し直してください（今の VM 引数：" + vmArguments + "）");
            return;
        }
        for (int i = 1; i <= 20000; i++) {
            SEARCH.find("商品" + i);
            if (i % 500 == 0) {
                System.out.println(i + "種類の言葉で検索：キャッシュに" + SEARCH.cacheSize() + "種類");
            }
        }
        System.out.println("最後まで動きました");
    }
}
