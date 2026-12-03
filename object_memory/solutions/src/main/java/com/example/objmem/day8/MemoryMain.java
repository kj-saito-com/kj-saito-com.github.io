package com.example.objmem.day8;

import io.micrometer.core.instrument.MeterRegistry;
import io.micrometer.core.instrument.simple.SimpleMeterRegistry;
import java.lang.management.ManagementFactory;
import java.util.List;

/**
 * 演習1：使えるメモリを小さくして、違う商品を取得し続ける（このファイルは変更しない）。
 * 実行するときに、VM 引数に -Xmx16m -XX:+UseSerialGC を付ける（付け方は、問題ページの2節「動かす」にある）。
 */
public class MemoryMain {

    private static final MeterRegistry REGISTRY = new SimpleMeterRegistry();                    // アプリに1つ
    private static final ProductClient CLIENT = new ProductClient(new ApiCaller(REGISTRY));   // アプリに1つ

    public static void main(String[] args) {
        List<String> vmArguments = ManagementFactory.getRuntimeMXBean().getInputArguments();
        if (!vmArguments.containsAll(List.of("-Xmx16m", "-XX:+UseSerialGC"))) {
            System.out.println("VM 引数に -Xmx16m -XX:+UseSerialGC を付けて、実行し直してください（今の VM 引数：" + vmArguments + "）");
            return;
        }
        for (int id = 1; id <= 100000; id++) {
            CLIENT.findProduct(id);
            if (id % 5000 == 0) {
                System.out.println(id + "種類の商品を取得：記録カードは" + REGISTRY.getMeters().size() + "枚");
            }
        }
        System.out.println("最後まで動きました");
    }
}
