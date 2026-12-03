package com.example.objmem.day6;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertSame;

import java.lang.reflect.Field;
import java.util.Arrays;
import java.util.List;

import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.context.annotation.AnnotationConfigApplicationContext;

/**
 * 演習2のテスト（このファイルは変更しない）。
 */
class InquiryScreenTest {

    private AnnotationConfigApplicationContext context;

    @BeforeEach
    void openContext() {
        context = new AnnotationConfigApplicationContext(AppConfig.class);
    }

    @AfterEach
    void closeContext() {
        context.close();
    }

    /** DI コンテナから InquiryService を受け取って、画面を作る。 */
    private InquiryScreen newScreen(String name, String address) {
        return new InquiryScreen(context.getBean(InquiryService.class), new Member(name, address));
    }

    @Test
    @DisplayName("1人だけが使うなら、その会員の問い合わせを受け付ける")
    void oneMember() {
        InquiryScreen screen = newScreen("佐藤", "東京");
        assertEquals("佐藤さん、この内容で送りますか：在庫はありますか", screen.confirm("在庫はありますか"));
        assertEquals("佐藤さんの問い合わせを受け付けました：在庫はありますか", screen.send());
    }

    @Test
    @DisplayName("確認をやり直したら、最後に確認した内容を受け付ける")
    void confirmAgain() {
        InquiryScreen screen = newScreen("佐藤", "東京");
        screen.confirm("在庫はありますか");
        screen.confirm("赤のペンの在庫はありますか");
        assertEquals("佐藤さんの問い合わせを受け付けました：赤のペンの在庫はありますか", screen.send(),
                "最後に確認した内容になっていません");
    }

    @Test
    @DisplayName("2人が続けて確認しても、それぞれの問い合わせを受け付ける")
    void twoMembers() {
        InquiryScreen satoScreen = newScreen("佐藤", "東京");
        InquiryScreen suzukiScreen = newScreen("鈴木", "大阪");
        satoScreen.confirm("ノートはいつ届きますか");
        suzukiScreen.confirm("ペンを返品したいです");
        assertEquals("佐藤さんの問い合わせを受け付けました：ノートはいつ届きますか", satoScreen.send(),
                "佐藤さんの画面の受付が正しくありません。会員と内容を、どの実体が持っているかを、図で確かめてください");
        assertEquals("鈴木さんの問い合わせを受け付けました：ペンを返品したいです", suzukiScreen.send(),
                "鈴木さんの画面の受付が正しくありません。会員と内容を、どの実体が持っているかを、図で確かめてください");
    }

    @Test
    @DisplayName("同じ会員が2つの画面を開いても、それぞれの画面で確認した内容を受け付ける")
    void twoScreensOfSameMember() {
        Member sato = new Member("佐藤", "東京");
        InquiryScreen first = new InquiryScreen(context.getBean(InquiryService.class), sato);
        InquiryScreen second = new InquiryScreen(context.getBean(InquiryService.class), sato);
        first.confirm("ノートはいつ届きますか");
        second.confirm("在庫はありますか");
        assertEquals("佐藤さんの問い合わせを受け付けました：ノートはいつ届きますか", first.send(),
                "1つ目の画面の受付が正しくありません。確認した内容を、画面ごとに別々に持っているかを確かめてください");
        assertEquals("佐藤さんの問い合わせを受け付けました：在庫はありますか", second.send(),
                "2つ目の画面の受付が正しくありません。確認した内容を、画面ごとに別々に持っているかを確かめてください");
    }

    @Test
    @DisplayName("InquiryService の Bean は、1つのまま")
    void singleBean() {
        assertSame(context.getBean(InquiryService.class), context.getBean(InquiryService.class),
                "DI コンテナが、受け取るたびに違う実体を渡しています。AppConfig は変更せずに直してください");
    }

    @Test
    @DisplayName("InquiryService は、フィールドを持たない")
    void serviceHasNoState() {
        List<String> names = Arrays.stream(InquiryService.class.getDeclaredFields())
                .filter(field -> !field.isSynthetic())
                .map(Field::getName)
                .toList();
        assertEquals(List.of(), names,
                "InquiryService に、フィールドがあります。呼び出しごとに違うものは、引数で受け取ってください");
    }
}
