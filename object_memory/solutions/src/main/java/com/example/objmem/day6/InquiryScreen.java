package com.example.objmem.day6;

/**
 * 問い合わせの画面。会員が画面を開くたびに、1つ作る。
 */
public class InquiryScreen {

    private final InquiryService service;
    private final Member member;
    private String text;   // この画面で最後に確認した内容

    public InquiryScreen(InquiryService service, Member member) {
        this.service = service;
        this.member = member;
    }

    /** 確認ボタンを押す。確認画面に出す文を返す。 */
    public String confirm(String text) {
        this.text = text;
        return service.confirm(member, text);
    }

    /** 送信ボタンを押す（先に確認ボタンを押しているものとする）。受付の結果を返す。 */
    public String send() {
        return service.send(member, text);
    }
}
