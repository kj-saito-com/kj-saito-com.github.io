package com.example.objmem.day6;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertSame;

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
class CsvDownloadTest {

    private static final String TOKYO = "店,今月,先月\n東京店,120,100\n";
    private static final String OSAKA = "店,今月,先月\n大阪店,80,90\n";

    private AnnotationConfigApplicationContext context;

    @BeforeEach
    void openContext() {
        context = new AnnotationConfigApplicationContext(AppConfig.class);
    }

    @AfterEach
    void closeContext() {
        context.close();
    }

    private String download(String shopName) {
        return context.getBean(CsvDownload.class).download(shopName);
    }

    @Test
    @DisplayName("1回だけダウンロードするなら、その店の売上が入っている")
    void firstDownload() {
        assertEquals(TOKYO, download("東京店"));
    }

    @Test
    @DisplayName("続けてダウンロードしても、頼まれた店の売上だけが入っている")
    void twoShops() {
        assertEquals(TOKYO, download("東京店"));
        assertEquals(OSAKA, download("大阪店"),
                "2回目のファイルが正しくありません。1回目に足した行を、どの実体が持っているかを、図で確かめてください");
    }

    @Test
    @DisplayName("同じ店を2回ダウンロードしても、同じ中身になる")
    void sameShopTwice() {
        assertEquals(TOKYO, download("東京店"));
        assertEquals(TOKYO, download("東京店"),
                "2回目のファイルが正しくありません。1回目に足した行を、どの実体が持っているかを、図で確かめてください");
    }

    @Test
    @DisplayName("SalesTable と CsvDownload の Bean は、1つのまま")
    void singleBeans() {
        assertSame(context.getBean(SalesTable.class), context.getBean(SalesTable.class),
                "SalesTable が、受け取るたびに違う実体になっています。誰が使っても同じものなので、1つのままにしてください");
        assertSame(context.getBean(CsvDownload.class), context.getBean(CsvDownload.class),
                "CsvDownload が、受け取るたびに違う実体になっています。1つのまま、CsvBuilder の作り方を直してください");
    }

    @Test
    @DisplayName("CsvBuilder は、みんなで使わない（Bean にせず、CsvDownload のフィールドにも持たない）")
    void builderIsNotShared() {
        assertEquals(List.of(), Arrays.asList(context.getBeanNamesForType(CsvBuilder.class)),
                "CsvBuilder が、Bean として登録されています");
        List<String> names = Arrays.stream(CsvDownload.class.getDeclaredFields())
                .filter(field -> !field.isSynthetic())
                .filter(field -> field.getType() != SalesTable.class)
                .map(field -> field.getName())
                .toList();
        assertEquals(List.of(), names,
                "CsvDownload に、SalesTable のほかのフィールドがあります。1回のダウンロードの間だけ使うものは、download の中で作ってください");
    }
}
