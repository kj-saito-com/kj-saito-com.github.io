package com.example.objmem.day8;

/**
 * 商品 API から、商品と在庫を取得する。アプリに1つだけ作り、みんなで使う。
 *
 * <p>条件：
 * <ul>
 *   <li>何種類の商品を取得しても、記録カードは「商品の取得」で1枚、「在庫の取得」で1枚にする</li>
 *   <li>それぞれのカードに、呼び出した回数が、全部の商品の分、数えられている</li>
 *   <li>取得する商品と在庫は、直す前と同じ</li>
 * </ul>
 */
public class ProductClient {

    private final ApiCaller caller;

    public ProductClient(ApiCaller caller) {
        this.caller = caller;
    }

    /** 商品を取得する。 */
    public Product findProduct(int productId) {
        String name = caller.get("/products/{id}", productId);
        return new Product(productId, name);
    }

    /** 在庫の数を取得する。 */
    public int findStock(int productId) {
        String stock = caller.get("/products/{id}/stock", productId);
        return Integer.parseInt(stock);
    }
}
