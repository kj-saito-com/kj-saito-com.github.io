package com.example.objmem;

import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習の準備ができたことを確かめるテスト（このファイルは変更しない）。
 */
class SetupTest {

    @Test
    @DisplayName("Java 21 以上で、JUnit のテストが動く")
    void ready() {
        int version = Runtime.version().feature();
        assertTrue(version >= 21, "Java " + version + " で動いています。Eclipse の JRE を、Java 21 に変えてください");
    }
}
