package com.example.objmem.day6;

/**
 * 問い合わせを受け付けるサービス。Spring の DI コンテナが作り、すべての画面で使う。
 *
 * <p>条件：
 * <ul>
 *   <li>どの順で呼ばれても、それぞれの画面の会員と、その画面で最後に確認した内容を受け付ける</li>
 *   <li>InquiryService の Bean は、1つのまま（AppConfig は変更しない）</li>
 *   <li>InquiryService は、フィールドを持たない</li>
 * </ul>
 */
public class InquiryService {

    // TODO: 演習2 上の条件を満たすように、このクラスと InquiryScreen を直す
    private Member member;   // 問い合わせ中の会員
    private String text;     // 問い合わせの内容

    /** 確認画面に出す文を返す。 */
    public String confirm(Member member, String text) {
        this.member = member;
        this.text = text;
        return member.name() + "さん、この内容で送りますか：" + text;
    }

    /** 問い合わせを受け付け、受付の結果を返す。 */
    public String send() {
        return member.name() + "さんの問い合わせを受け付けました：" + text;
    }
}
