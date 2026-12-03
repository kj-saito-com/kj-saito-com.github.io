package com.example.objmem.day5;

import java.util.Locale;

/**
 * 採番器。注文番号を「受付日-番号」の形で、1から順に作る（このファイルは変更しない）。
 * 番号が3けたに足りないときは、先頭を 0 で埋める。
 */
public class OrderNumberGenerator {

    private final String receptionDate;
    private int lastNumber = 0;

    /**
     * @param receptionDate 受付日（4月10日なら 0410）
     */
    public OrderNumberGenerator(String receptionDate) {
        this.receptionDate = receptionDate;
    }

    /** 次の注文番号を返す。呼ぶたびに、番号が1つ進む。 */
    public String next() {
        lastNumber++;
        return String.format(Locale.ROOT, "%s-%03d", receptionDate, lastNumber);
    }
}
