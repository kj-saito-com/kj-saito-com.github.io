package com.example.objmem.day7;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * サーバーが持っている、セッションの一覧（このファイルは変更しない）。
 * 本物の Web アプリでは、サーバーが用意する。
 */
public class SessionStore {

    private static final Map<String, Session> SESSIONS = new ConcurrentHashMap<>();   // セッション ID → セッション

    private SessionStore() {
    }

    /** ログインする。セッションを作り、ログインした人の名前を取っておく。 */
    public static void login(String sessionId, String userName) {
        Session session = new Session();
        session.setAttribute("user", userName);
        SESSIONS.put(sessionId, session);
    }

    /** ログイン中のセッションを返す。なければ null を返す。 */
    public static Session get(String sessionId) {
        return SESSIONS.get(sessionId);
    }

    /** ログアウトする。セッションを一覧から取り除く。 */
    public static void logout(String sessionId) {
        SESSIONS.remove(sessionId);
    }
}
