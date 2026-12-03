package com.example.objmem.day7;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;

import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習1のテスト（このファイルは変更しない）。
 */
class OrderScreenTest {

    private final OrderScreen screen = new OrderScreen();
    private Session sato;
    private Session suzuki;

    @BeforeEach
    void login() {
        SessionStore.login("T001", "佐藤");
        SessionStore.login("T002", "鈴木");
        sato = SessionStore.get("T001");
        suzuki = SessionStore.get("T002");
    }

    @AfterEach
    void logout() {
        SessionStore.logout("T001");
        SessionStore.logout("T002");
    }

    @Test
    @DisplayName("完了するまでは、足した明細が1つの注文にたまる")
    void addItems() {
        assertEquals("入力中：[ノート×2]", screen.addItem(sato, "ノート", 2));
        assertEquals("入力中：[ノート×2, ペン×1]", screen.addItem(sato, "ペン", 1));
        assertEquals("注文しました：[ノート×2, ペン×1]", screen.complete(sato));
    }

    @Test
    @DisplayName("完了したら、次の注文は空の状態から始まる")
    void nextOrderAfterComplete() {
        screen.addItem(sato, "ノート", 2);
        screen.complete(sato);
        assertEquals("入力中：[ペン×1]", screen.addItem(sato, "ペン", 1),
                "前に完了した注文の明細が、次の注文に入っています。セッションが、どの注文を指しているかを、図で確かめてください");
    }

    @Test
    @DisplayName("取り消したら、セッションに注文が残らず、次の注文は空の状態から始まる")
    void nextOrderAfterCancel() {
        screen.addItem(sato, "ノート", 2);
        assertEquals("注文を取り消しました", screen.cancel(sato));
        assertNull(sato.getAttribute("order"), "取り消したのに、セッションが注文を指し続けています。注文の入力が終わるのは、完了したときだけではありません");
        assertEquals("入力中：[ペン×1]", screen.addItem(sato, "ペン", 1),
                "取り消した注文の明細が、次の注文に入っています");
    }

    @Test
    @DisplayName("完了したら、セッションに注文が残らない")
    void completeRemovesOrder() {
        screen.addItem(sato, "ノート", 2);
        screen.complete(sato);
        assertNull(sato.getAttribute("order"), "完了したのに、セッションが注文を指し続けています");
        assertEquals("入力中の注文はありません", screen.complete(sato), "同じ注文を、もう一度完了できてしまいます");
    }

    @Test
    @DisplayName("完了しても取り消しても、ログインした人の名前は残る")
    void userRemains() {
        screen.addItem(sato, "ノート", 2);
        screen.complete(sato);
        assertEquals("佐藤", sato.getAttribute("user"), "セッションから、注文ではないものまで取り除いています");
        screen.addItem(sato, "ペン", 1);
        screen.cancel(sato);
        assertEquals("佐藤", sato.getAttribute("user"), "セッションから、注文ではないものまで取り除いています");
        assertEquals(sato, SessionStore.get("T001"), "ログアウトしたことになっています。取り除くのは注文だけです");
    }

    @Test
    @DisplayName("1人が完了しても、ほかの人の入力中の注文は残る")
    void otherSessionRemains() {
        screen.addItem(sato, "ノート", 2);
        screen.addItem(suzuki, "消しゴム", 3);
        screen.complete(sato);
        assertEquals("入力中：[消しゴム×3, ペン×1]", screen.addItem(suzuki, "ペン", 1),
                "ほかの人の入力中の注文が変わっています");
    }
}
