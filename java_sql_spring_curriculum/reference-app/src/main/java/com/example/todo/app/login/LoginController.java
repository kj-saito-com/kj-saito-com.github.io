package com.example.todo.app.login;

import org.springframework.stereotype.Controller;
import org.springframework.web.bind.annotation.GetMapping;

/**
 * ログイン画面を表示する。ログイン処理そのもの（POST /login）は Spring Security が行う。
 */
@Controller
public class LoginController {

    @GetMapping("login")
    public String loginForm() {
        return "login/loginForm";
    }
}
