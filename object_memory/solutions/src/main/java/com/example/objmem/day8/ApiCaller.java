package com.example.objmem.day8;

import io.micrometer.core.instrument.MeterRegistry;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.TimeUnit;

/**
 * 商品 API（商品の情報を返す、別のアプリ）を呼び出す、社内の共通部品の代わり（このファイルは変更しない）。
 * 本物の通信はせず、答えを作って返す。うまく終わった呼び出しの回数と時間を、自動で記録する。
 */
public class ApiCaller {

    private static final int BUFFER_SIZE = 128 * 1024;   // 128KB

    private final MeterRegistry registry;

    public ApiCaller(MeterRegistry registry) {
        this.registry = registry;
    }

    /**
     * 商品 API を呼び出して、答えを返す。
     *
     * <p>パスに {id} のような { } を書くと、values の値を前から順に入れて呼び出す。
     * 例：get("/shops/{id}", 5) は、/shops/5 を呼び出す。
     *
     * @param path 呼び出すパス。かかった時間は、このパスごとに記録する（{ } に値を入れる前の、渡されたままのパス）
     * @param values { } に入れる値
     */
    public String get(String path, Object... values) {
        long start = System.nanoTime();
        String answer = send(fill(path, values));
        long time = System.nanoTime() - start;
        registry.timer("api.requests", "path", path).record(time, TimeUnit.NANOSECONDS);
        return answer;
    }

    /** パスの { } に、値を前から順に入れる。 */
    private static String fill(String path, Object... values) {
        String filled = path;
        for (Object value : values) {
            filled = filled.replaceFirst("\\{[^}]*}", String.valueOf(value));
        }
        return filled;
    }

    /** 商品 API に送り、届いた答えを文字にして返す。 */
    private static String send(String path) {
        byte[] data = productApi(path).getBytes(StandardCharsets.UTF_8);
        byte[] buffer = new byte[BUFFER_SIZE];   // 届いた答えを受け取る場所（本物の通信部品が使う配列の代わり）
        System.arraycopy(data, 0, buffer, 0, data.length);
        return new String(buffer, 0, data.length, StandardCharsets.UTF_8);
    }

    /** 商品 API の代わり。/products/5 なら商品名を、/products/5/stock なら在庫の数（番号に10を足した数）を返す。 */
    private static String productApi(String path) {
        if (path.matches("/products/\\d+")) {
            return "商品" + path.split("/")[2];
        }
        if (path.matches("/products/\\d+/stock")) {
            return String.valueOf(Integer.parseInt(path.split("/")[2]) + 10);
        }
        throw new IllegalArgumentException("商品 API に、このパスはありません：" + path);
    }
}
