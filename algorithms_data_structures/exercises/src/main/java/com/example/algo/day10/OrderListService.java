package com.example.algo.day10;

import java.util.ArrayList;
import java.util.List;

/**
 * 演習3：注文の一覧に、会員の名前を付ける。
 */
public class OrderListService {

    /** 退会などで、会員の表に行がないときに出す名前 */
    private static final String NO_MEMBER = "（退会）";

    private final MemberTable memberTable;

    public OrderListService(MemberTable memberTable) {
        this.memberTable = memberTable;
    }

    /**
     * 「注文番号 会員の名前」の行を、orders の順に並べて返す。会員の表に行がなければ、名前は（退会）にする。
     * 送る SQL は、会員 ID の種類が m 種類なら、m ÷ 1,000 を切り上げた回数にする（0件なら0回）。
     *
     * @param orders 注文。同じ会員の注文が、いくつも入っていることがある。null や、null の入ったリストは渡せない
     */
    public List<String> toLines(List<SalesOrder> orders) {
        // TODO: 演習3 注文1件ごとに SQL を送っている。会員を findByIds でまとめて取り出す形に直す。
        //       1. 注文から、会員 ID を重ならないように集める
        //       2. 集めた ID を、MemberTable.MAX_IN 件ずつに分けて findByIds に渡し、「会員 ID → 会員」の Map に入れる
        //       3. 注文を順に見て、Map から会員を引き、行を作る
        List<String> lines = new ArrayList<>();
        for (SalesOrder order : orders) {
            Member member = memberTable.findById(order.memberId());
            lines.add(order.orderNo() + " " + (member == null ? NO_MEMBER : member.name()));
        }
        return lines;
    }
}
