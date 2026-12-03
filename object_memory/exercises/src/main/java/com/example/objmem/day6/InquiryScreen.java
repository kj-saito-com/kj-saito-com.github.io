package com.example.objmem.day6;

/**
 * 問い合わせの画面。会員が画面を開くたびに、1つ作る。
 */
public class InquiryScreen {

    // TODO: 演習2 InquiryService に合わせて、このクラスを直す（フィールドも、どのメソッドも書き換えてよい）
    private final InquiryService service;
    private final Member member;

    public InquiryScreen(InquiryService service, Member member) {
        this.service = service;
        this.member = member;
    }

    /** 確認ボタンを押す。確認画面に出す文を返す。 */
    public String confirm(String text) {
        return service.confirm(member, text);
    }

    /** 送信ボタンを押す（先に確認ボタンを押しているものとする）。受付の結果を返す。 */
    public String send() {
        return service.send();
    }
}
