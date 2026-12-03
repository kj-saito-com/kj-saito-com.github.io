package com.example.objmem.day8;

import java.lang.management.ManagementFactory;
import javax.management.JMException;
import javax.management.ObjectName;

/**
 * GC をしたあとに、クラスごとの実体がいくつ残っているかを数える道具（このファイルは変更しない。読まなくてよい）。
 * 演習で確かめるためのもので、業務のコードには書かない。
 */
final class HeapCounter {

    private HeapCounter() {
    }

    /** GC をしてから、type の実体がいくつ残っているかを返す。 */
    static long count(Class<?> type) {
        try {
            // JDK の「クラスごとの実体の数」の表。各行は「順番: 個数 バイト数 クラス名」
            String table = (String) ManagementFactory.getPlatformMBeanServer().invoke(
                    new ObjectName("com.sun.management:type=DiagnosticCommand"), "gcClassHistogram",
                    new Object[] {new String[0]}, new String[] {String[].class.getName()});
            return table.lines()
                    .map(line -> line.trim().split("\\s+"))
                    .filter(columns -> columns.length >= 4 && columns[3].equals(type.getName()))
                    .mapToLong(columns -> Long.parseLong(columns[1]))
                    .sum();
        } catch (JMException e) {
            throw new IllegalStateException("実体の数を調べられませんでした", e);
        }
    }
}
