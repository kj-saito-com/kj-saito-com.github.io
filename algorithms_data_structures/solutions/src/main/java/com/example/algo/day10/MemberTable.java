package com.example.algo.day10;

import java.util.ArrayList;
import java.util.Collection;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;

/**
 * データベースの会員の表の代わりをするクラス。演習3で使う（このファイルは変更しない）。
 * 本物のデータベースにはつながず、送った SQL の回数だけを数える。
 */
public class MemberTable {

    /** IN の中に一度に書ける会員 ID の数 */
    public static final int MAX_IN = 1_000;

    private final Map<String, Member> rows = new HashMap<>();
    private int sqlCount;

    public MemberTable(Collection<Member> members) {
        for (Member member : members) {
            rows.put(member.memberId(), member);
        }
    }

    /**
     * SELECT * FROM members WHERE member_id = ? を1回送る。
     * 行がなければ null を返す。
     */
    public Member findById(String memberId) {
        sqlCount++;
        return rows.get(memberId);
    }

    /**
     * SELECT * FROM members WHERE member_id IN (?, ?, …) を1回送る。
     * ORDER BY がないので、返す行の順番は決まっていない。ない会員の行は、返らない。
     *
     * @throws IllegalArgumentException memberIds が0件のとき（IN の中が空の SQL は、エラーになるデータベースが多い）。
     *                                  MAX_IN 件より多いとき
     */
    public List<Member> findByIds(Collection<String> memberIds) {
        if (memberIds.isEmpty()) {
            throw new IllegalArgumentException("IN の中が空です");
        }
        if (memberIds.size() > MAX_IN) {
            throw new IllegalArgumentException("IN の中が " + MAX_IN + " 件を超えています：" + memberIds.size() + "件");
        }
        sqlCount++;
        List<Member> result = new ArrayList<>();
        for (String memberId : new HashSet<>(memberIds)) {
            Member member = rows.get(memberId);
            if (member != null) {
                result.add(member);
            }
        }
        return result;
    }

    /** これまでに送った SQL の回数を返す */
    public int sqlCount() {
        return sqlCount;
    }
}
