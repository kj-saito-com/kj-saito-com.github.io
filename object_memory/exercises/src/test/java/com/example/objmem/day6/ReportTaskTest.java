package com.example.objmem.day6;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.lang.reflect.Modifier;
import java.util.Arrays;
import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習1のテスト（このファイルは変更しない）。
 */
class ReportTaskTest {

    private static final List<String> TOKYO = List.of("東京店の売上レポート", "東京店の今月：120万円", "東京店の先月：100万円");
    private static final List<String> OSAKA = List.of("大阪店の売上レポート", "大阪店の今月：80万円", "大阪店の先月：90万円");

    private final DocumentStore store = new DocumentStore();
    private final DocumentWriter writer = new DocumentWriter(store);   // 1つを、みんなで使う
    private final SalesTable sales = new SalesTable();

    private ReportTask newTask(String shopName) {
        return new ReportTask(writer, sales, shopName);
    }

    /** 番号で選んだ文書の中身と、文書の数を確かめる。 */
    private void assertDocuments(List<List<String>> expected) {
        assertEquals(expected.size(), store.size(), "文書の数が違います。レポート1つにつき、文書を1つだけ作ってください");
        for (int id = 1; id <= expected.size(); id++) {
            assertEquals(expected.get(id - 1), store.read(id),
                    id + "番の文書の中身が正しくありません。文書の番号を、どの実体が持っているかを、図で確かめてください");
        }
    }

    @Test
    @DisplayName("レポートを1つだけ作るなら、その文書に売上が入る")
    void oneReport() {
        ReportTask tokyo = newTask("東京店");
        tokyo.begin();
        tokyo.writeSales();
        assertDocuments(List.of(TOKYO));
    }

    @Test
    @DisplayName("1つずつ順に作るなら、それぞれの文書に売上が入る")
    void oneByOne() {
        for (String shopName : List.of("東京店", "大阪店")) {
            ReportTask task = newTask(shopName);
            task.begin();
            task.writeSales();
        }
        assertDocuments(List.of(TOKYO, OSAKA));
    }

    @Test
    @DisplayName("2つのレポートを同じころに作っても、それぞれの文書に売上が入る")
    void twoReports() {
        ReportTask tokyo = newTask("東京店");
        ReportTask osaka = newTask("大阪店");
        tokyo.begin();
        osaka.begin();
        assertEquals(2, store.size(), "begin を2回呼んだのに、文書が2つできていません。文書は、begin の中で作ってください");
        assertEquals(TOKYO.subList(0, 1), store.read(1), "begin のあとの1番の文書は、東京店の題名だけのはずです。売上は、writeSales の中で書き足してください");
        assertEquals(OSAKA.subList(0, 1), store.read(2), "begin のあとの2番の文書は、大阪店の題名だけのはずです。売上は、writeSales の中で書き足してください");
        tokyo.writeSales();
        osaka.writeSales();
        assertDocuments(List.of(TOKYO, OSAKA));
    }

    @Test
    @DisplayName("同じ店のレポートを2つ同じころに作っても、それぞれの文書に売上が入る")
    void sameShopTwice() {
        ReportTask first = newTask("東京店");
        ReportTask second = newTask("東京店");
        first.begin();
        second.begin();
        first.writeSales();
        second.writeSales();
        assertDocuments(List.of(TOKYO, TOKYO));
    }

    @Test
    @DisplayName("文書を作った直後に、ほかの文書が作られても、自分の文書に売上が入る")
    void anotherDocumentIsCreatedJustAfter() {
        // create が番号を返す前に、ほかの店の文書も作られる DocumentStore
        DocumentStore busyStore = new DocumentStore() {
            @Override
            public synchronized int create(String title) {
                int documentId = super.create(title);
                super.create("ほかの店の売上レポート");
                return documentId;
            }
        };
        ReportTask tokyo = new ReportTask(new DocumentWriter(busyStore), sales, "東京店");
        tokyo.begin();
        tokyo.writeSales();
        assertEquals(TOKYO, busyStore.read(1), "1番の文書の中身が正しくありません。DocumentStore の create が返した番号を、そのまま使ってください");
        assertEquals(List.of("ほかの店の売上レポート"), busyStore.read(2), "ほかの店の文書に、書き込んでいます");
    }

    @Test
    @DisplayName("DocumentWriter のフィールドは、store だけ")
    void writerHasNoState() {
        List<String> names = Arrays.stream(DocumentWriter.class.getDeclaredFields())
                .filter(field -> !field.isSynthetic())
                .map(field -> field.getName())
                .toList();
        assertEquals(List.of("store"), names,
                "DocumentWriter のフィールドが、store だけになっていません。レポートごとに違うものは、引数で受け取ってください");
    }

    @Test
    @DisplayName("ReportTask に、static フィールドはない")
    void taskHasNoStaticField() {
        List<String> names = Arrays.stream(ReportTask.class.getDeclaredFields())
                .filter(field -> !field.isSynthetic() && Modifier.isStatic(field.getModifiers()))
                .map(field -> field.getName())
                .toList();
        assertEquals(List.of(), names,
                "ReportTask に、static フィールドがあります。この演習では、static フィールドを使わずに直してください（クラスに1つなので、番号を入れると、すべてのレポートで共有してしまいます）");
    }
}
