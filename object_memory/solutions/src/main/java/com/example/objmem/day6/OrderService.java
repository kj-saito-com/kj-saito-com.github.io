package com.example.objmem.day6;

/**
 * 注文を受け付けるサービス。アプリに1つだけ作り、すべての画面で使う。
 *
 * <p>条件：
 * <ul>
 *   <li>どの順で呼ばれても、それぞれの画面の会員の名前とお届け先を返す</li>
 *   <li>OrderService の実体は、1つのまま</li>
 *   <li>OrderService のフィールドは、INSTANCE だけにする</li>
 * </ul>
 */
public class OrderService {

    private static final OrderService INSTANCE = new OrderService();

    private OrderService() {
    }

    /** アプリに1つだけの OrderService を返す。 */
    public static OrderService getInstance() {
        return INSTANCE;
    }

    /** 会員の注文の受付を始め、画面の見出しを返す。 */
    public String start(Member member) {
        return member.name() + "さんの注文画面";
    }

    /** 注文を受け付け、お届けの案内を返す。 */
    public String finish(Member member, String productName) {
        return member.name() + "さんの注文（" + productName + "）を、" + member.address() + "へお届けします";
    }
}
