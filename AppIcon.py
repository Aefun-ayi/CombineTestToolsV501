"""Xiaohua app icon, also used by the Windows executable and installer."""

import base64

from PyQt5.QtGui import QIcon, QPixmap

# PNG rendition of 工具箱.ico embedded for the single-file PyInstaller build.
_ICON_PNG = (
    b"iVBORw0KGgoAAAANSUhEUgAAAGAAAABgCAMAAADVRocKAAABgFBMVEX8+O7W5/qpyOkAAABSV27F2/PqpG+60+9/f/9V"
    b"gLGYt9kzOFFHS2Pw7OiewebotLv22NNudow4R2hIRVZsZ3b1xbjy5tqKhpD5ycU8Q1uNmK1qi7FVVaqppquoutG2tbfT"
    b"mG6KqczLycl/f79QZofZ1tTwusFZhLO0wtbmnmlYgrFZY3qOeYe0hWWoemVji7eUo7mliZQ9U3ZWdJdrk8A/f78A//9d"
    b"hrRtV1WUlJqRdXB8pMd0lLloXGvc8P+MaVyKaG/Qpq9ycn1CPU5VqqoAAP/st4v01bhTfq5jbITIurnCjGleibl6hJcq"
    b"LEVokLZJXoGxmqOgv+CevuD6sXaFjqKYcl1cfKFehbFWga9iiLRSfq57YVvFwb6ulZrdoHFxjcaoeV1/qNSRttqEb4JU"
    b"f65nfqGRtrbor7bvwJrprYHgiprKqJPJn6qircGvoJ6zd4O2boKbgXrolJxhT09cUFUAAAAAAAAAAAAAAAAAAAAAAAAA"
    b"AAAAAAAAAAAAAAD3URsXAAAAgHRSTlP+/v4A//7//gK9/////v/////////////////9A////////wT////U//+V////"
    b"/zT//////gQBNP///w3//////////wMB//+P////9P//Lf//////////UWJRYv////8J//8H/7j/B///////////////"
    b"////AAAAAAAAAAAAAIQyBbIAAAklSURBVHjavZqHe9o6F4dtIeNg2R82Nhjj2IywQkggo81o0qy2GW3T3d7uu8e35///"
    b"HckYsC1ISrn3PC3Pk+HfqzN0pEgWUjG7v7i0dG9hJru3tLR4P64nRL9cuJX6Sru1MAWwAD/8Zfv9eWZGO3+//UugwgXc"
    b"XkyltjutrSpC8kyGUHWr1dlOpRZv8wDA3c7sK5ImfIVpkrKf2WZiccCt1J3OFhLhd8SvMBidiLY6d1K34oClVK+lgLz4"
    b"1QYaSqsHghHAUuobF81DPkAg95uQEADugb40J3mGkIBwbwRYSD15JM9RHwjyoydBpgVWn3daaK76QECtO6xaKWAx1VHm"
    b"rA8EpQPCDLCY6m2JwjyqJ/KluNWjBIFm4KevD5AgttvxIP1EsyAAZXsr+qtfXK53xfYrlZAVKfrtrW0QF2DOnY9nQDKw"
    b"0ZeEu18gr7UNQkyMiRHLwjmIC/dvf9samwKSah7uEMfwb5wVwbcIwdRUR4pOhta3t+8L0QgJpdN0Ol3Z2yG4dKOZJ0jG"
    b"QB6M9JMxEpZS76sjJa2+k2ZWOSRq6QaAkjOUT8ao+j61BIDzF2NDze2l00ME9q9JhWQRdaSPVRyN0YtzACymMmNF2iYP"
    b"00OrfCCPp+r75nD4qkpJxI8WagZCtJBqDduQJHqnn9OVyhDx0MTSlPDQ0hkMvXvMYlQSpPGG1EotACAzAgivzPTygXW0"
    b"NkTsqO1J+o/D8KjqerZY/FGlSYgCMgnAxc7Lyl7x2LZeh26snfp8fSMMj7l33NT15rpJPdGmASRJw0cvV7vFfDH7aYhY"
    b"NfvT9FX1UxP0s9lj6k9kJnAAkrP2cs3Wi4AorlvfDXJ92hfZc3fvBp93x/XxcbOoF3/NZrMsCW1RmgIQa+Thy7V1HYx6"
    b"0f0QOFEhfUGU2n3buFhZWbkw3FL78UDfOchmi3oT5LPNA5oEjwdAg8xIok8q6bX1Ijyj6/l88dnOahAlYlgOlIzVtcEM"
    b"C4flqVqgrDd/ZQCLAuwRQKJlGgP8/ZQB8iAOTmSLWSsg7Jkfyo3x7Y89yO+zJhs9A3RZGXEBWggomekAAP+AUMyunw5S"
    b"nY9usOywgg7Wj5sRgDQCaHwArSJm+uXewetwYheiAGvYHhy1mw1yQCeCszIdAPMs/XCPAYpFe5ABsOWz2A7RGutADn7W"
    b"DHNg8gFB3KQAUDliOchah6OulI/vQccBINulhAMKgxBJw8aTBNAQpa0s1T9Yezkcf0JfsNUIwTlqZlkzckoTAANjgMNj"
    b"cOGAhWeZffyW3EWXowDsWM2/0W+pvjSySYBVu1hk7W45/YB5wNunR2MEhC7tRfgCTQf0TajKilXsvqby+bP8n7kBAqvF"
    b"XMAqa90leTqAzmSYVt0j+PxNz3MrdGClBAH+r/jTAXLboaGvUD/yZ0EG+BFK5pmZK18DkHBYm2f5sIYeCDcmRB3gAoyd"
    b"QWHml68FCF4cUELXAvqnowU5nZ6WA2qNaC0Z6FoAajtrNwY0vMvLKKEvXQOQkGT8NyZfefhXLkFb3/vHJzs2HariBEAI"
    b"lmV/fGNE1/zDw7WuzUEULumnHsm06vhjBJkHQNLFTmT8332GLNcmpyE64VS1fR0A4Z14DiaWkWfbZS0aJAfL0wFSicTK"
    b"6PPqv8tcB3R8RciVZUSzAEuaPA0gq4dR/VWTwB8XZQ4AE0yIQ5zYXCDVkMABJB2ogDyokCRhlzQEj+QcEpvPxOIDggMZ"
    b"aSWWgf/hRgMDQU2cwagG8yKXS7jgB2JcQJusRgNEfEFogwpsm2OzjDBADiwOsEUOYOAAW3CGtpzeIzWqBQArBrgkubbg"
    b"Uf1cLEaw4x/IcQBjk2AZ1rOCTcf5mA0zFqMyUNn4EwBMahMBsrr3gErTTvrgrMC06xdMBcdKtZbb2MjhDYw3koCyNAnQ"
    b"hogUCmdnZ/pAzs5t5EAJLO6Bhp8+fVrHvlzHdhxQEtEEgO/ExlnO1fFTXEf7G1Ziudmog1WVuhVfF6YA+ma8o2GqsilX"
    b"c7uJZo0332xubr7BtAwMNZJlNClEJZyYThtUZXMTJ7tFGW+6rosD8sdxBFmZBHATAOGkDipvcDiTy+XybriPrxnw54g3"
    b"7HzWqO2Rx3EA8wnxAJq9Uq+vDPWP/rn2L3vU70KWpuuF4nq4/JDABZQEJENEg12uDSuocfSX/xx5nM5K7XidAVRiBHXK"
    b"A4RJLtAHeE261rU8Xu8uFHStdhDs70hf9unpdAIgI8ceGxCf0LAnLm6+abLzBJXA6TcHgGDO0HCGHhS4h9g1NuO4P9oN"
    b"CslxrjAPgOQ+KcOD3ont1fgH5GVPq514Rq12UuP+mAEINgybnd8nAAYxCQRYq3n2CTfQ2q5hN4TG7m6Dvx2G8lFVE+KP"
    b"+ABNK5FwaLOd8ZcNTF6hquJzQkSpohVksFC2n814f2BhpIQuJAGlK7tcbpQNY3fKRmiqlYj/PNAHAgcAGydIQ2Pm+w/v"
    b"qo8UxAUEpii+ZFkz6+9elUb6NOQcgKLUyMls8oUTUmqP63MA6Dn44BPrSzOg0fljqn0loj8EtEYAhNqAwKeedvNKpeqw"
    b"OBBDiemDLD0UXBz3YJAImHLPdPbsNRSN9RPdwwQWz7g+84Ce/J4rEQDNRNVwTMtrFISJFG3wbZj3lpkzqLyP4gDlnJ38"
    b"vq1GASzXigsTH3e9j2FPBcECVS0UQqCmf/QMlTh1lz2AEiZW37KT3+0tSUYcRHXfwOwgzfYua3qhMNb7a5fQr+BgLYeN"
    b"kjJBHv4gZIfj92/DDZGU+GnwmFItuUYddnAOLCQHlnVi0ZVXNR0npz7ddKtVZaI8AtHWHTjehzuETiwJw5IdWrW6v++6"
    b"PxvUfnbd/f2h9CR1loIOvaCgd0RuIkYDe6FcYy/QRJMlt8euWOAmJ8N1gefKuPZzNNVEJRNcEk11YXYbOBBe1FXFeQPE"
    b"6vCijl01KnMmwJXv6KqRXZaiuRJENH5ZSq9737nzJIjIfTd+3UsvrN89UsQ5ZVoWlUfvohfWlPCk9b00D4QsSt+3nsSv"
    b"3IOXBlyFIf40szF5xeW9NMDeVOhlXAVJYuTQ50sMnkSKm+lxX3sIXtzodVr7VWXW6EADbnV6k17cGLx68kPvbWfWV086"
    b"b3s/THn15A94eeb3eP3n/6/TNg42nSK4AAAAAElFTkSuQmCC"
)


def app_icon():
    pixmap = QPixmap()
    pixmap.loadFromData(base64.b64decode(_ICON_PNG), 'PNG')
    return QIcon(pixmap)
