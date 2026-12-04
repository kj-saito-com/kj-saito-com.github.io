package com.example.objmem.day6;

/**
 * 文書サービスに、文書を書く部品。アプリに1つだけ作り、みんなで使う。
 *
 * <p>条件：
 * <ul>
 *   <li>何人が、どの順で使っても、それぞれが作った文書に書き足す</li>
 *   <li>DocumentWriter は、1つのまま、みんなで使う</li>
 *   <li>DocumentWriter のフィールドは、store だけにする</li>
 *   <li>ReportTask に、static フィールドは作らない</li>
 *   <li>DocumentStore の create が返した番号を、そのまま使う</li>
 * </ul>
 */
public class DocumentWriter {

    private final DocumentStore store;

    // TODO: 演習1 上の条件を満たすように、このクラスと ReportTask を直す
    private int documentId;   // 作った文書の番号

    public DocumentWriter(DocumentStore store) {
        this.store = store;
    }

    /** 新しい文書を作る。 */
    public void create(String title) {
        documentId = store.create(title);
    }

    /** 作った文書に、1行を書き足す。 */
    public void append(String line) {
        store.append(documentId, line);
    }
}
