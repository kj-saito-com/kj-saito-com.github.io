package com.example.objmem.day6;

/**
 * 注文画面。会員が画面を開くたびに、1つ作る。
 */
public class OrderScreen {

    private final OrderService service = OrderService.getInstance();
    private final Member member;

    public OrderScreen(Member member) {
        this.member = member;
    }

    /** 画面を開く。画面の見出しを返す。 */
    public String open() {
        return service.start(member);
    }

    /** 注文ボタンを押す（先に画面を開いているものとする）。お届けの案内を返す。 */
    public String order(String productName) {
        // TODO: 演習1 OrderService に合わせて直す
        return service.finish(productName);
    }
}
