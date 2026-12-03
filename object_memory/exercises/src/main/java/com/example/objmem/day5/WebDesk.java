package com.example.objmem.day5;

/**
 * Web の注文を受け付ける窓口。
 */
public class WebDesk {

    private final OrderNumberGenerator generator;

    // TODO: 演習1 採番器を自分で作らず、受け取るように直す
    public WebDesk(String receptionDate) {
        this.generator = new OrderNumberGenerator(receptionDate);
    }

    /** 注文を1件受け付け、注文番号を付けて返す。 */
    public Order accept(String productName) {
        return new Order(generator.next(), productName, "Web");
    }
}
