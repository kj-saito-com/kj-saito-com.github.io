package com.example.algo.day10;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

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
        Set<String> idSet = new HashSet<>();    // 重ならないように集める
        for (SalesOrder order : orders) {
            idSet.add(order.memberId());
        }

        Map<String, Member> membersById = new HashMap<>();
        List<String> ids = new ArrayList<>(idSet);
        for (int from = 0; from < ids.size(); from += MemberTable.MAX_IN) {    // 0件なら、1回もまわらない
            int to = Math.min(from + MemberTable.MAX_IN, ids.size());
            for (Member member : memberTable.findByIds(ids.subList(from, to))) {
                membersById.put(member.memberId(), member);
            }
        }

        List<String> lines = new ArrayList<>();
        for (SalesOrder order : orders) {
            Member member = membersById.get(order.memberId());
            lines.add(order.orderNo() + " " + (member == null ? NO_MEMBER : member.name()));
        }
        return lines;
    }
}
