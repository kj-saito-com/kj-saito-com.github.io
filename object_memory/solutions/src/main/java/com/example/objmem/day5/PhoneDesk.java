package com.example.objmem.day5;

/**
 * 電話の注文を受け付ける窓口。
 */
public class PhoneDesk {

    private final OrderNumberGenerator generator;

    /**
     * @param generator 注文番号を付けるときに使う採番器
     */
    public PhoneDesk(OrderNumberGenerator generator) {
        this.generator = generator;
    }

    /** 注文を1件受け付け、注文番号を付けて返す。 */
    public Order accept(String productName) {
        return new Order(generator.next(), productName, "電話");
    }
}
