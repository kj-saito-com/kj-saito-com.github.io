package com.example.todo.app.login;

import org.springframework.stereotype.Controller;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;

/**
 * ログイン画面を表示する。ログイン処理そのもの（POST /login）は Spring Security が行う。
 */
@Controller
@RequestMapping("/login")
public class LoginController {

    @GetMapping("/loginForm")
    public String loginForm() {
        return "login/loginForm";
    }
}
