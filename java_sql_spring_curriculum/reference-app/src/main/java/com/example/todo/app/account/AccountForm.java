package com.example.todo.app.account;

import java.io.Serializable;

import org.terasoluna.gfw.common.validator.constraints.ByteMax;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

/**
 * アカウント登録画面の入力値。
 */
public class AccountForm implements Serializable {

    private static final long serialVersionUID = 1L;

    @NotBlank
    @Size(min = 4, max = 50)
    @Pattern(regexp = "^[a-zA-Z0-9_]*$")
    private String username;

    /** BCrypt は72バイトまでしか扱えないので、文字数ではなくUTF-8のバイト数で上限をチェックする。 */
    @NotBlank
    @Size(min = 8)
    @ByteMax(value = 72, charset = "UTF-8")
    private String password;

    @NotBlank
    private String confirmPassword;

    public String getUsername() {
        return username;
    }

    public void setUsername(String username) {
        this.username = username;
    }

    public String getPassword() {
        return password;
    }

    public void setPassword(String password) {
        this.password = password;
    }

    public String getConfirmPassword() {
        return confirmPassword;
    }

    public void setConfirmPassword(String confirmPassword) {
        this.confirmPassword = confirmPassword;
    }
}
