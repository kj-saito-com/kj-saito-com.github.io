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

    public DocumentWriter(DocumentStore store) {
        this.store = store;
    }

    /** 新しい文書を作り、文書の番号を返す。 */
    public int create(String title) {
        return store.create(title);
    }

    /** 番号で選んだ文書に、1行を書き足す。 */
    public void append(int documentId, String line) {
        store.append(documentId, line);
    }
}
