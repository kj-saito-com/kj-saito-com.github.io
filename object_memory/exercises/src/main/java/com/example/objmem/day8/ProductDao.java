package com.example.objmem.day8;

import java.util.Arrays;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.stream.IntStream;

/**
 * データベースから商品を読むクラスの代わり（このファイルは変更しない）。
 * 本物のデータベースは使わず、どんな言葉でも100件の商品を作って返す。
 */
public class ProductDao {

    private static final int BUFFER_SIZE = 1024 * 1024;   // 1MB

    private final AtomicInteger readCount = new AtomicInteger();

    /** keyword に当てはまる商品を、先頭から100件返す。 */
    public List<Product> findByKeyword(String keyword) {
        readCount.incrementAndGet();
        byte[] buffer = new byte[BUFFER_SIZE];   // 届いたデータを受け取る場所。メソッドが終われば、要らなくなる
        Arrays.fill(buffer, (byte) 1);           // データを受け取る代わり
        return IntStream.rangeClosed(1, 100)
                .mapToObj(i -> new Product(keyword + " " + i, i * 100))
                .toList();
    }

    /** データベースを読んだ回数を返す。 */
    public int getReadCount() {
        return readCount.get();
    }
}
