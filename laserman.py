import os
import sys
import time
import threading
import base64
import configparser
import re
import io
import urllib.parse
import urllib.request
import tkinter as tk
from tkinter import ttk, messagebox
import requests
from requests_toolbelt import MultipartEncoder, MultipartEncoderMonitor
import winsound
from PIL import Image
import pystray
from pystray import MenuItem as item
import websocket

# Автоматическое определение имени конфигурационного файла
base_name, _ = os.path.splitext(os.path.abspath(sys.argv[0]))
CONFIG_FILE = base_name + ".ini"

# Дефолтная заглушка иконки (Base64 строка зеленого квадрата, чтобы программа запускалась без ошибок)
ICON_DATA = """
iVBORw0KGgoAAAANSUhEUgAAAgAAAAIACAYAAAD0eNT6AAAACXBIWXMAAA7DAAAOwwHHb6hkAAAAGXRFWHRTb2Z0d2FyZQB3d3cuaW5rc2NhcGUub3Jnm+48GgAAIABJREFUeJzs3Xd4VFX+BvD33JlJDyGU0JEqHUEEbNhZe/3JrmvZVUgCqNjWronXBBTLruvak+C6dsW1gW1F194VdcEKUkOHBAKElLnf3x8UEXInM5m599yZeT/Ps8+6Obe8G5Oc75x77jkKRORpYpp+1K9ojxSrPaDyYKlciJULGK2hpDUgrQHVGkAGBJlQyACQCqAVAD+A1ntcMhNAyh5fawRQs8fXNgIIAqgG0ADBZiiphVJbtn9NqiGqGiJVgKqGT1UjGFwLK7AGa601qqysIdbfCyKKHaU7AFEyk+suagt/Y1eoxu4QoxsUukKpbrCkMxQ6AGi/4z9x+Lsq6wG1GsBaKKmEGJWALANkKQTL4fMvU+aDa3SnJEpWcfhHhSh+iGkaaFjWDT5/H0iwN5TRB5A+AHoD6AMgQ3NE3bYB+AWCBTCwABYWwqcWAI0LML9miZo5M6g7IFGiYgFAFCNiju8M+AbCwiAoNRAigwDsByBLd7Y41QCoZRD5DgrzIfIdgPnwNc5X5iPbdIcjincsAIgiJKbpR7CyHyAjYGAERI0AMAzbn62T8xoA/AzgSwBfwlBfYnPtXHXnY1s05yKKKywAiEIQ0zTQuLwflBoNhQMBNQqQwQACurPRbwQB/ACozyDWJ/DhE8zfOJ+PEIjssQAg2o2YF2YBjQfDsg6FqNFQGA0gR3cuapHNEHwBQz6BUh8CDR8o85Fq3aGIvIIFACW17R1+w4Gw1KEQOQQKh2HvV+QoMVgAfoBSH8CyPoQPbyuzYrnuUES6sACgpCJTpqSibe0hsNQxgIwF1P4ADN25SAsBMA8Kb0IZbwLynjLLtuoOReQWFgCU8MScOBBB6zhAxkKpw8BX76hpdRB8CIU5EOt1lM74Wm0vEogSEgsASjgybpwPg3IPgiUnATgVQH/dmSgurQHwBqBmYVvj6+r2h/dcKZEorrEAoIQg5vmtYQVOxvYO/3cAsjVHosRSC+BtiLwMn/9FrmBIiYAFAMUtMSe0QVCdBKhxUPgdOHmP3GEB+BjATAR9z6lpD1bqDkTUEiwAKK5sXzu/fhyAcVA4HIBPdyZKahaATyAyE0HjGXVL2UrdgYjCxQKAPE/M89Ng+cYCxnnYPsTPT/rkRb+ODBjqCWWWrdMdiCgUFgDkSWKaBqzKsQB2dvpcT5/iyTaIehU+PIYVeIVbI5MXsQAgT5EbLugGn/9sABMB9NSdhygGqqDUTFjBB1XpjLm6wxDtxAKAtBOzMANB+T2UXACoMeDPJSWuzyF4BPXqCXVb2UbdYSi58Q8taSNmwb6wMB6QfEC11Z2HyEXbAMyCWHer0hkf6g5DyYkFALlKxo3zYUCrEyDGJVA4GvwZJPoSImWorXuCWxqTm/jHl1wh5qQ8BIOToGQyoDrqzkPkQVWAqkAweJ+aNmOJ7jCU+FgAkKPELBgGUZMhch6AdN15iOKABcGr8OFuZZbP0R2GEhcLAIq57a/wLT8Zoi6DwhG68xDFL/kCYtwFX+dnlWk26k5DiYUFAMWMFBYG0MH6I5S6BsBA3XmIEsgSAHfBUOXcsphihQUARU2uPC8TGWn5gPoLIN105yFKYOsAdR8aAveoW+9brzsMxTcWANRick1hDlLkUihcCqCN7jxESWQzFB6E8t3BnQmppVgAUMTk6vHZSPNdCOAaALm68xAlsa1QUgFl3abMh1foDkPxhQUAhY0dP5Fn1UGpf0E13sxCgMLFAoCateMZ/8UArgXQWnceIrK1Y0TAP42PBqg5LADI1o5Z/RdAKRNAJ915iChsmwHcByPtFmXes0l3GPImFgC0FzFNA8Hl50KpmwH00J2HiFpKVkGMafBVlSlzZr3uNOQtLADoN6R44tGAdSeAYbqzEFHMLIVIEUorHlOA6A5D3sACgAAAcuP4fjB8pQDG6c5CRI75FGL9hTsQEsACIOnJ9fkdEFAmBPkA/LrzEJHjBEqegjKuU2bZUt1hSB8WAElKTNMPq/IiADcDyNGdh4hcVwvgHzACU5V5/2bdYch9LACSkBQVHA6FewAM0Z2FiLRbDpEbVGnFo7qDkLtYACQRMcd3huWbDuBc8N89Ee1O8DaAS1Rp+XzdUcgd7ASSgIwb50P/nClQaiqATN15iMiz6qEwHRvSblH33FOnOww5iwVAgpOiwiFQUg5gtO4sRBQ3FgCqUJWU/Vd3EHIOC4AEJYWFAXSUKwCUAEjRnYeI4o5AqXKo1Ku4mmBiYgGQgKRowiFQRjmAAbqzEFHcWwlDLlZmxfO6g1BssQBIIGJOaQWpLYWoiwEYuvMQUQIRzIblm6SmPVipOwrFBguABCHFhScCeACQbrqzEFHCqobINSitKOeSwvGPBUCcE3NSHqzgveASvkTkFsEc+HwFynxwse4o1HIsAOKYFOePBdS/wK16ich9myBylSqtKNMdhFqGBUAcEvP8NFgBE8BV4LN+ItJJ8Bx81kRlztigOwpFhgVAnJGigkFQeBLAUN1ZiIh2WArBn1Rp+bu6g1D4WADECQEUigsuAXAbgFTdeYiI9mBByb1QG69S5sx63WGoeSwA4oBcn98BPvUwFE7QnYWIqBmfw8C5yiz/SXcQCo3Pjz1OzMLT4Ffz2PkTUZwYCQtfS3HBpbqDUGgcAfAoufK8TGSk3QWgQHcWIqIW+jcMq5ATBL2JBYAHiTmhDyzjeQBDdGchIoqOWgYjeKYyZ3ymOwn9Fh8BeIwUF54Iy/gM7PyJKCFIN1jGu1JUmK87Cf0WRwA8Yscs/6sB3AIWZkSUiJQqg6qawrcEvIEFgAeIOaUVrG2PAjhVdxYiIod9iaD1f2rajCW6gyQ7FgCaSdHE/aDkeUB66c5CROSSdTDwR2WWz9EdJJlxqFkjKS44B8r6iJ0/ESWZdrDwuhQXXCP8IKoNv/EaiGn6YVVOBXCN7ixERJq9hDr1Z3Vb2UbdQZINCwCX7di+93kAh+jOQkTkEfNhBE9R5sO/6A6STFgAuGjH+/2vAuirOwsRkbfIehjGacos+0B3kmTBOQAuEbPgYFjGx2DnT0TUBNUWlsyRooKzdCdJFiwAXCDFheNg4S0A7XRnISLysFQoPCnFhabuIMmAjwActmNDjLvA7zURUfiUVEB1naxMs1F3lETFTskhO2b63wtgou4sRERx6g0Yab9X5j2bdAdJRCwAHCBXj89Gmu8ZAMfrzkJEFOe+hSEnKrNiue4giYYFQIzJDZO6wBecDWCY7ixERAmiEgZOUmb517qDJBIWADEkZsEwWHgVQCfdWYiIEsxGQJ2uSsr+qztIouBbADEi5sQDYMkcsPMnInJCDiCviVl4mu4giYIFQAyIOfEwWNZbgGqrOwsRUQJLhSXPSnHhON1BEgELgCiJOfE4WNbrAFrpzkJElAQCgDwlRQXjdQeJdywAoiDFE06GZb0AIF13FiKiJOKDQsWOdVaohVgAtJAU5/8RMP4NIE13FiKiJKQA/F2KC4t0B4lXfAugBaS4oADAg2ABRUTkBbepkvJrdYeINywAIiTF+RcB6h7we0dE5CHqPpSUTVGA6E4SL9iJRUCKC64BMF13DiIiaoJSZVCdJyvTtHRHiQccwg6TFBXcCHb+RETeJVIIa0WF8MNtWPhNCoMUF0wB8A/dOYiIKAxK/qFuruAbAs3gCEAzpDj/AgB3685BRERhEnWJ3FRws+4YXscRgBDEzD8TlnoagE93FiIiipCo61RpGR/d2mABYEPMwtNgyUwAft1ZiIiohQR/UaXlf9Mdw4tYADRBivPHAmoWgFTdWYiIKCoCUYWqtKxCdxCvYQGwBymacAiU8QaATN1ZiIgoJoIQnKtKy5/WHcRLWADsRooKR0PJmwCydWchIqKYagCs/1MlM2bpDuIVLAB2ELNgGCy8DSBXdxYiInLENhhyojIr3tYdxAtYAACQGyZ1gS/4CYCuurMQEZGjaiDGGFX60De6g+iW9OsAiDmlFXzBV8HOn4goGWRDWa/KDRd00x1Et6QuAKSwMABr23MAhurOQkRErukMX+BVuaYwR3cQnZK6AEBHuQfAWN0xiIjIbTIYKdbTYppJu9ZL0hYAUlxYBGCi7hxERKSJUsdBlj+gO4YuSTkJUIrz/wCop5Ck//+JiGg3oq5RpWW3647htqTrAKUofwyUehNc5Y+IiLYTAOepkvIndAdxU1IVAGIW9oclHwJoozsLERF5yjYYOFqZ5R/pDuKWpCkAxCxsB0s+BtBHdxYiIvIiWQ9DHazM8p90J3FDUkwCFHNcCix5Eez8iYjIlmoLS70s5pRWupO4ISkKAEjruwAcojsGERF5nfRDcNtjkgQj5AlfAEhxwTkQXKg7BxERxQmFU1BccK3uGE5L6ApHzPyhsNTHADJ0ZyEiorhiwTBOVOZDr+sO4pSELQDk2sm5SGn8HEBv3VmIiCgubYAlB6ipFYt0B3FCQj4CENM0EGh8HOz8iYio5drAUM+LWZiQo8gJWQBAKm+Gwgm6YxARUdwbBsFDukM4IeEeAYhZcBIsvIRELW6IiEgDNUmVlCVUIZBQBYCYE/rAMj4H0Fp3FiKn1TY24qf1G9FoiZb7+w2FfdvmIN2ftJupUXJpgFhHqtIZH+oOEisJUwDIledlIiPtYwBDdGchctK2xiCumfMZ7v/iOzRaltYsfsPAxSMHYvoxo5Dq82nNQuSC5TB8I5T54BrdQWIhcYbJM9LuAjt/SgLXvfUZ/vHZPO2dPwA0Whb+/uk83PD2F7qjELmhK6zgo4mySFBCFABiFp4GoEB3DiKn1QctPPDF97pj7OXez+ajPqi/ICFywbEoKrxId4hYiPsCQMzxnWFJue4cRG5YWLUJdcGg7hh7qQsG8UvVJt0xiNyh5A4x84fqjhGtuC4ABFCwfBUA2unOQuQGLwz722nwcDaiGEuDpZ4U8/w03UGiEdcFAIoLrwBwvO4YRESUdAZBAtN0h4hG3BYAUlQwCJCpunMQEVGSElwuZn7cLjoXly/winl+Giw8CSCuh1+IYq22Yh8oo9GRa4vlR3r+EkeuTRSnFCz1sFyfv5+6pWK17jCRis8RAAncASDuJ2AQEVHc6wC/issVAuNuBECKC46FICFewXDK6i212FLvzKdA0mv5pi26I9havmkLMgMB3THIAZkpfnTITNcdw8tOlaL8QlVaUaY7SCTiajEDMSflwQp+C6CD7ixe9Oi3P+P6tz5HZY13OwlyFh8BkFO6ZGfi1qNH4ryhfXVH8aotsIIj1NSHf9QdJFzx9QjACt4Ldv5NevGHxfjzi++w8yciR1TWbMGfXnwHM7/7RXcUr8qE4fuXmGbc9KtxE1SKC08EME53Dq8qee8r3RGIKAlM//Ab3RG8bDSs5ZN1hwhXXBQAYk5pBciDunN4lQCYv7ZKdwwiSgL/W70BevafjBfqVrnhgm66U4QjLgoAyLbbAHTVHcPLuA47EbmhwbIgwhIghGwY/rj4wOr5AkCKJh4EQaHuHERERGFROEGK8/+gO0ZzPF0AyJQpqVBWBTyek4iI6LfUvWIWenqfGm+vA5BbWwSogbpjxLsbi27B1pz2umNQDKiN6/HX0mt1x2jSX4qmQ3La6o5BMZC+aR2mlVynO0a8awcLtwMYrzuIHc8WAFJUOASQq3XnSASSnoHNPq6anAiy0jJ1R7AlaZn8OUsQ6akZuiMkCLlAzMKnlVn2H91JmuLJoXUxTQPKeggAlxUjIqL4ZclDYl6YpTtGUzxZAMBacSmgDtIdg4iIKEo9IA036Q7RFM8VANvfn5RS3TmIiIhiQnC5mAXDdMfYk+cKAPj8fwXg3QedREREkfHBwn3isf13PFUASFH+GABn6s5BREQUYwejuOBs3SF255kCQEzTD6Xug8cqJCIiotiQO+WawhzdKXbyTAEAa8UUAEN0xyAiInKG6ohU3KA7xU6eKADEnJQHiCdnSRIREcWOXCo3ju+nOwXgkQIAVrAEgGeGRYiIiBySAsO4Q3cIwAMFgNyYPwDABN05iIiI3KFOFrPgGN0ptBcAMNRf4eEliYmIiGLOwp1imlr7YK03FzP/KADH68xARESkwX6wVpynM4C2AkBM04ClPPEchIiIyH0yTa48T9vCd/pGALZXPvtruz8REZFeXZCRdomum2spAMQclwKgWMe9iYiIPORqMSe00XFjPSMAwdxJgPTScm8iIiLvaA1RV+m4sesFgFx5XiaUXO/2fYmIiDxJ1KVyw6Qubt/W/RGA9LTLAXRw/b5ERETelA6fdZ3bN3W1AJBrJ+dC4Uo370lEROR9UiA35vd0847ujgCkNFwOLvlLRES0pxQYytVRANcKgO1bIKopbt2PiIgozpzv5iiAeyMAqbgcQGvX7kdERBRfAvAZ17p1M1cKgO2f/kXbYgdERERxQeQCt0YB3BkBSJFLAeS6ci8iIqL4FYChrnHjRo4XAGJemAWFS52+DxERUYK4wI11AZzfhjfYUAgFLcsc0nbBtZXIy2105NrbGoNoCFqOXJv2Vr1hre4ItqqXL0J2m/a6YySNgM9Amt/nyLWDHv45SxIp8AcvA+DoCoHKyYtLYWEAHWUBgO5O3ifZCQCjpFx3DPKA2op9oAxnij2x/EjPX+LItSm+BIvyYShHuw8CtqAhZR91633rnbqBs48AOlrngp0/ERFRpDIRaJjk5A0cKwAEUID6i1PXJyIiSmxyiVx+ebpTV3duBKA4/xQAgxy7Pu2iAGQEnJ/OQd4nugNQwssI+KE4/O+WPGRtvsCpizv5COAKB69NexjRqZ3uCOQB/LNMThvRqR1/ztykcJmYpiN9tSMXlaIJwwF1mBPXpqbdevQo+FiVE5GD/IaB6UeP0h0j2fQFKk9w4sLOjBsrxff+XXZItw744IJTUPzOF/hm9QZHX83b2tCIumCwybaUlBRkZDj2yCrpWUELm2pqdMdoUmpKCgyf+zuMJ4v6+gYE7X7vfD5kOvgYMOAzsF+HNig98gCM7pLn2H3IRhCXApgd68vG/COjmJPyYAWXAEiL9bXJGya8/B4e/vrHJtseuPYKnHoJd3x2ytYVy9DngNG27TpfA1zw5WfI6NTVkXsT8NI/7sTk6X9rsu2CYfvi4VMOdzkRucqQ/ZRZ8W1MLxnLiwEArMbJYOdPREQUO4KY76Yb0wJACgsDgJoYy2sSERElPVHnyHUXtY3lJWM7AtBBTgfQKabXJCIionQEGs6P5QVj/QhgcoyvR0RERAAAmRzLVwJjdiExC/tDgbNQiIiInNEbqDwqVheL3QiAWJPBdUiIiIicYyFm+wPEpACQyy9Ph6jzYnEtIiIisnWq3DCpSywuFJsRgKzNfwCQG5NrERERkR0/fNb5sbhQbAoAhfExuQ4RERE1QyZIDB65R10AyI35PQEcGu11iIiIKCw9UZQfdb8b/QiAgQng5D8iIiL3KCPqbYKjKgC2v49o/CnaEERERBQJ+b1cPT47mitENwJgVY4FpFtU1yAiIqJIZSLNODOaC0T7CICv/hEREWkR3ev3LS4AxCzMAHBqNDcnIiKiFjtczPwW78Hd8hGAIE4DkNXi84mIiCgaBizjDy0/ucXkjy0/l4iIiKInZ7f0zBYVAGJOaAOF37X0pkRERBQT+4s5cWBLTmzZCEDQ+D2AlBadS0RERLEjVoseA7T0EUCLnzkQERFRDAnOaslpERcAYha2g+LSv0RERB6xrxQVDIr0pMhHACw5HYA/4vOIiIjIKf8X6QkteQQQ8U2IiIjIQcrhAkDM81sDODLSmxAREZGjhsqN4/tFckJkIwBW4GRw9j8REZH3KP/pkRweWQEg6rSIjiciIiJ3KOuUSA4PezKfmONSYMnYyBNRMvly/ncY9t4c3THC1mgJaurrUddo6Y4SlqUrVoRsf+NrCxkBZ+bo1jaE/h698sor6N65syP3jrVUv4HslBT4DaU7Sti+mDdfdwTyPDVars/voG6pWB3O0RH8pcg9ApCo9h6mxFcx63VUzHpdd4ykddq9y7Td+9Lim7Xdm4gAAAb8xnEA/hXeweGy5KSWJiIiIiI3yInhHhnJHIATWpCEiIiI3HOsmOPCmqwfVgGwY6OB3lFFooSRk8YXQYi8pHVaqu4I5B2tYLUZE86B4Y0AWHJ8VHEooRzSrYPuCES0m0O7ddQdgbxEWceFc1iYjwA4+59+dcaAnji+TzfdMYgIwAl9u+H0AT10xyAvEYTVZzf7Dsz21/9abwCQGXUoShiNloV7P/8Ory1YhvVbt+mOE7Hlm7Zg9ZbaJtvSMzPRNq+Ty4kiY4kgKAIRQCkFv9r+324QETTK9v9WCvApBcOle7fUhrWrsHXz5ibbOmSmo2ur+Pvz1i4jDcf36YaLRg6E32jpxq6UoASNqou6pWxlqIPCeA0w51Cw86c9+A0Dl40ejMtGD9YdpUWufPNT/PXjb5tsO+3ww5E99o8uJyInbZrzNJ5+5ZUm284d2hd3jh3tciIiRyn45SgAT4Q6qPmyMcyhBCIiIvKK5h/dh1EAKBYARERE8eVYaeYxf8gCYMfuf8NjGomIiIgcpjrixvz+oY4IPQJg+cY0ewwRERF5j2EcFrI55Mkq9MlERETkUcqKogAQsAAgIiKKR6IOD9VsWwCIeWEW+PyfiIgoXnURc3wvu8YQIwCNBwMIOBCIiIiI3BD02Y7k2xcAlnWoI2GIiIjIHQZsNwYKMQKgDnQiCxEREblEYNuXN1kA7Fg8YKRjgYiIiMgNA3as6bOXpkcAzIkDADR5AhEREcUNBcvf5Af6pguAoMXhfyIiooRgNNmnN10AGIpbYxERESUEabJPb7oAED7/JyIiShDhFQBijksBZJDzeYiIiMgF7eSGC7rt+cW9RwCCOUMApLiRiEiXgGH/Bmx9Y6OLScgNDfUNtm2pPu53Rkkg4N9rZd+9f/KV2t+VMEQaZafaL3K5ZfMWF5OQG2o219i2ZaVwwVNKApaEUQBg74OIEk3rNPtBrkXLl7uYhNyweJn9v9Pc9FQXkxDposIpAPY+iCjR9MltZdu2YPkypErQxTTkpFRpxM+V9gVAqJ8FogQSugCQceN8AIa4FodIk37t7Ne5CloWWm9c7WIaclJO9SqIiG17qJ8FogTSXcwJbXb/wm9HAAa16gkg081ERDp0z8lCx6wM2/a1P37jYhpy0qofv7Vt65ydgW6t+CePkkRQ/eYNv98WAJbi63+UFBSAI3t0sm1/4Y3XEeBjgLgXkCBeeuM12/ajenR2MQ2RbqEKAKiBbkYh0umEvt1t21ZXbUCr5T+4mIackL30O6ytrrZtD/UzQJRwFH7Tx/+2AFAsACh5nN6/R8hXwJ595jFOBoxjqdKIp595zLY9OyWAU/vt42IiIt0kRAEgwgKAkkZmwI/fD+xl276wshLy9bsuJqJYCn75DhavXGnb/odBvZER8LuYiEi7ph8BiGkaAPq5HodIo6sOHgpDKdv2+x57BB2qK11MRLGQV7UcDzz5qG27TylcdfBQFxMReYHqKNdd1Hbn//p1BKBhWTfwDQBKMv3btca4gT1t20UED/z9VrTfZv8cmbylTd1G3H/39JCv/p01uDf2bZvjYioij0it3/VB/9cCwOfvoyUMkWa3HzMamSGGgtdt3IhH7ypF+9oqF1NRS7SrrcLjf70ZGzZutD0mKyWA6UePcjEVkYdY6L3zH3ebAyAsACgpdc/JgnnEiJDHLFuzBvffegPy1i92JxRFLG/dYtx/6w1YvnZtyONKjhiBrnz3n5KWaqoA+LUqIEo2Vxw4BGN7dQl5TFVNDaZOLULww1nIsOpdSkbNybQa0PjBy5g6rQjVNfab/gDAcX264dLRg11KRuRFv37Y5wgAEQBDKTx++pHonpPV7LEznnsWT029Clk/fMJCQKMMqx5Z33+Mx0uvwMP/ntns8T1aZ+PR044IOemTKAns6ut3/SZIccG34D4AlOR+WFeNMY/Mwrqt28I6Pi0lBaceeSR6D94fVl53bAxkIsgOxhE+EeQ0bIGxZil++t9XmPXf/6KuIbwCrH1GGj644BRO/COCrFclFe2A3xYAm8G3AIjw5cp1OP6J17A2zCJgd6mBAHJz28BISYURsN9ymMJnNdRD6uuxvmo96hsaIj4/LzMdr519HPbv1M6BdERxyGjIVeYj1QoA5LqL2iJQv053JiKv+Gn9Rhz3xGtYVB36mTJ5W+/cVnj9nOPRpw23/CXaxZD9lFnx7fY5AKn13TTHIfKUfdvmYO7EM3BmiDUCyNtO6bcPPss/jZ0/0Z4soxvw6yRA7ohBtIec1BQ8e+YxePDEQ9EmPVV3HApT2/Q0lJ88Bi/+4Xf890bUtO4AsH31E0u67TYdgIh2UAAmjhiAMwb0hPnOl3j46x+xrZEbBHlRmt+H/OH9cdPh+6NdRpruOEQeJt2AnQUAFB8BEIXQPiMN951wCG48bDj+8el8PPbtz6is2aI7FgHo2ioT5w3ti0tGDULHrAzdcYi8T6ndCgCluiDEutlEtF2nrAzcevRITDvqAPx38Qr8Z2El3l68At+sWo8Gy9IdLykEDAPDOrbFUT0749jeXXH4Pp34bj9RJGT3EQCR0EugEdFvGErh6J5dcHTP7b86jZaFgx5+GV+saHoZ2gvPGodjjj7KzYhxa85bb+P+p5te2OeAzu3x8fhT4DeMJtuJKCydgV2PANBBYxCiuOc3DKT7fbbtpx19BAafeKqLieJXFizbAiDd72PnTxS9PGDXWwDCAoCIiCg55Ih5fpohpukHVK7uNEREROSWlDwD9Sva47e7AhIREVEiC0oHAykc/iciIkoqSuUZsKS97hxERETkJivPgPD5PxERUVIRlWtAsQAgIiJKKgZyDEBa685BREREbpLWBoAc3TGIiIjIRaJyOQJARESUdKS1AcURACIiouSiWhsQZOuOQURERG5SWQZEpeuOQURERG7o1MsHAAAgAElEQVSSdAMKGbpjEBERkasyDIAjAEREREkm3QA4AkBERJRkMgxAOAJARESUXNINACwAiIiIkothAPDrTkFERETu8gPw6Q5BlOiumn4n9n3iKd0x4sJPyyp1RyBKCn5wBIAoJiwR27ZvFi7CNwsXuZgmMYX6HhNRZAxwBIAoJlbUbNUdIeHxe0wUOywAiGJkU1297ggJj99jothhAUAUI9mpKbojJLxWafweE8WKoTsAUaI4b0hf3RESHr/HRLFjAAjqDkGUCG4+cgS6tcrSHSNhdW2VCfOIEbpjECUMP7YXAHwTgChKCsCjpx2BIx+dbXtMm4x0vPjA3QikprkXLA401G3DGRdehnVb7Cf5/fOUw6FczESU6HYWAEQUA0f06IRjenXBnF+afpd9w9Za1NZuQ5+xJ7mczNu+fXlmyM5/bK8uOKZXFxcTESU+PgIgirE7x46Goew/q04oKoHaxtfZdlJ1tZhYPM2+HcCtR49yLxBRkmABQBRj+3Voi3EDe9q2L1+7Du8++6SLibztnacfx5I1a2zb/zCoN0Z0audiIqLkYABo0B2CKNHcevQopPjsX7KZWDodsqnKxUQetXkTLpx2h21zwDBQeuQBLgYiSh4GoLbpDkGUaHq2zkb+8P627Ru3bMXzM8pcTORN/y57AFWbN9u2F47ojz5tWrmYiChpiAFIre4URInopsP3R3ZKwLb9L3fdh+DalS4m8hZr/Wpc9Y8HbNszA37cOGa4i4mIkkqtAYCzkYgckJeZjktHD7Ztr29sRPndd7mYyFse/Ntfsa3efmnfKw4aio5ZGS4mIkoqWzkCQOSgqw/ZD3mZ6bbtJQ8/jm1LFrqYyBvqli3CLY88YdveLiMNVx40xMVERMlGcQSAyEnZKQFcd+iwkMfccov9K3CJ6o7bpofc2vfGMcPRinsrEDlpqwFRHAEgctCFBwxEr9xs2/aKWa+jev7XLibSa+N3X+P+52fZtu+Tk4VJBwxwMRFRMpJaAwbsp+ASUdRSfAZuOjz0GvZX32QCluVOIJ1EcN3NpSEPKT3yAKT6uEkpkcO2GACqdacgSnTnDumDYR3b2rbP/ugzrPj0fRcT6VH5yXt48f2PbduH5LXBOUP6uJiIKFnJBgMQFgBEDjOUwtRmFrS56EYTKpi4C3MqK4jLbioJecz0o0eFXEaZiGJFVRsQxQKAyAUn9u2OI3t0tm3/9Psf8cOcV11M5K7v//MKPpz3vW37mO4dcULfbi4mIkpq1QbAAoDILdOPHhVyS9vzrymCqkvAebl121BwgxnykOnc8IfIRVJtABYLACKXjOrSHqf272HbvmTNGnzy4kz3Arnkk+efwcKVq2zbT+/fAwd36+BiIqIkJ4ojAERum370KPgN+42CxhdNBTZvcjGRwzZvwsSSW22bfWHMjyCiGFOy0YCh1urOQZRM+rXNwZ/362vbXrV5M157/BH3Ajns1UcfxtqN9gXNBcP6YWD7XBcTEREgaww0GKt1xyBKNiVHHICMgN+2/aLpf4O1Pv5/NaVqLS65427b9jS/D8WH7+9iIiICABhYbWCttQaA/ZqcRBRznbMzcNHIgbbt2+rr8dgD97uYyBn/uvcebK2rs22/ZNRgdGuV6WIiIgIANGC1AgApLlgPoI3mOERJpXpbPXrf8zQ21DbdQRpKYeEnHyC1W0+Xk8VGfeUS9Bp1sO2a/63TUrBwyllok57qcjIiQk1Wxs6ZSPE/1kgUZ1qnpeDqg/ezbbdEcMdt011MFFt33XF7yA1/rjt0GDt/Ij1q1F131W4vAIQFAJEOl44OPQR+//OzsPnn71xMFBubf5qPu599wba9c3YGLh45yMVERLSb1QCwvQBQWKk1ClGSSvP7UHRY6ElwV99YBIT4JO05IigqCb3hz81HjAg5CZKIHLUK2FkAQC3XmYQomY0fHvo1uBff/xhr537qYqLorPnqEzzz9nu27f3a5uD8/fZ1MRER/YaSpcCuAkCW6cxClMx8SqH0iNAL4Vx47Q1QVhxsFBQM4tIbbwp5yK3NLIRERA4TtQzYWQAYigUAkUZnDAi9FO6H877HwnfnuJioZRa++ybe/WaebfuoLu1xWoilkInIDbJbAQAs1ZiEiND8Zjj51xUB9fbv1OumGuoxuejmkMc0txkSEblh90cAdQ0cASDSbEz3jji+j/12uD8sXY65s+1n1uv25ax/Y96iJbbtJ/TtFnI7ZCJyiWHsNgJw6z/XAdimMw8RAbcdMwqGsv+MfEFRCbB1s4uJwlS7BYXmLbbNhlKYeuRIFwMRka26lF8LALV9KeBftAYiIgzJa4OzB/e2bV9TVY23n37cxUTheevJR7Fi3Xrb9nOG9MHwjm1dTERENjaqW+9bD/w6BwCALNSVhoh+VXrkAUj1+WzbJ069DVa1fWfrNtm4ARfecqdte4rPgHn4CBcTEVEIC3b+w24FgFrQ1JFE5K4erbMxccQA2/Yt2+ows/whFxOF9sxD96Omtta2ffIBA9ErN9vFRERk79e+freluGQhOD+XyBNuPGw4/vn1j6ipb2iy/cq778eb//PGEsFvvP2ObVt2SgA3jBnuXhgiaobVVAHAEQAir2ifkYYrDx6Km975ssn2oGXh1Tlvu5wqclcdPBTtM9J0xyCiX+163P/rIwCLBQCRl1xx4BB0zMrQHaPF2mek4bIDh+iOQUS7k6bmAPxYtRh8FZDIM7JSArhhzDDdMVrspsNHIDsloDsGEe0uiJ92/uOuAkDNnBkEfm0gIv0mjhgQl51oVkoABfv31x2DiH5rnbqlYvXO//HbHTkUvDGriIgAAAHDwPjh/XTHiNiE4f2Q4uOGP0QeM3/3//Hb31BRLACIPOaOsaPjahQgKyWAO8aO1h2DiPYiv+nj/aEaiUi/gGHgukOH4fq3P7c9ZuCAQegzwJ0Jdwu+/x+++36+bfv1hw5DgNv9EnmPGCEKAEPNhyWu5iGi5k0cMQDT3p+LLQ2NTbYHGurRacyJcPq3V4lg2byvbNszAn4UjuCzfyJPUqEeAaDzAvBNACLPaZOeinOH9rVt/2bBz8irWu54jryNlZj7k/1c4T8N7Yu26Xzvn8iTDMO+AFCm2QjIPHcTEVE4Lj9wSMi1Oue+87rjGb56+1XbNgXgktGDHc9ARC1SqcwH1+z+hSYe1Km5bqUhovD1a5uD3/Xuats++7130bZuo2P3b1O3Ca9+8IFt+7F9umFAu9aO3Z+IovL1nl9gAUAURy5r5hP2uq/ed+zea798DyL2swyay0ZEGins1bfvXQAI7Gf4EJFWzX3KfuKlF5EVrIv5fTOtBjw96yXb9uZGJ4hIMyVhFACbM78F0PRUYyLSSgG4NMQn7a11dTAW7DXSFzXfz19iyzb7+cFXHDSUe4kSeVljGCMA6q67agH86EogIorYn/YLPdP+meefRQBWzO7nh4XnXvy3bXub9FScM6RPzO5HRDFXjakVi/f8YtOrdSh86nQaImqZdH/od+2XrVmD1qt+idn92qxagMWrVtm2TxoxAJkBv207EWkm+Exh72VCmi4ALGEBQORhF48cFHK1vXdfeyFm93rvzVds2wKGgckHDIzZvYjIAQY+afrLTfKxACDysM7ZGThzYE/b9g++/RZ5m9dGfZ+8zWvw3lf284LHDeyFrq0yo74PETlINf2hvukC4IcN8wBsdjIPEUXnLwcNDdn+84dzor5Hc9cINSGRiDxBAOOzphqaLADUzJlBCL5wNhMRRWNEp3Y4uFsH2/bn/vM6WjdsbfH1cxpr8e83/2Pbfki3DhjVpX2Lr09ErvhZmWXrmmqwf4jIiYBEnhdq8Z2gZWHrvCYf/YVl67cfoTEYDHFvd3YfJKIoKNXkp38gVAEA60MnshBR7JwxoCd6ts62bX/iheeQJpEv65EqQTzz8ou27fvkZOG0/vtEfF0icpnAdv1u+wKgzvceAPvyn4i08ykVchZ+VU0NMpbMt223k7lkHtZtrLZtv3jUIPhDvIVARB5h4F37JhvqtrKNAP7nSCAiipmC/fsjKyVg2/7SSzNhhFjDf0+GCGbPft62PTPgx/hh/SLKSERarIVZZruwX+gSXsl7MY9DRDHVOi0F5++3r23794uXoH3VsrCv137DMsxbaL+Q0Pjh/dAmPTWijESkgeDdphYA2il0ASCKBQBRHLhk9CAYyn41/s/fejXsa33+tv2xCsBFIwdFEo2IdFEI2YeHLgAaGt9DiOqBiLyhb5scnNC3m2376x99iHa1Vc1ep13dRrz+kf3835P27Y5+bXNalJGIXGaI7fN/oJkCQN36z7UA5sU0EBE5ItQrgQCw8ouQfwsAACs+/W8z9+Crf0RxYh3QNWT/Hc403uiXEyMixx3dswv269DWtv2p2bOQHayzbc+06vHsq7Nt2wfn5eLInp2jykhELlGYo0wz5Lag4RQAb8YoDhE5bMoo++fz2+rrIT/Zr+uvfvwCW+vsC4TLDxwC+1kGROQpVvN9d/MFgKHeBWD/V4GIPOPcoX3QITPdtv2ZF55FQPZe3sMvgudesn/1r31GGs4e3CcmGYnIBVZj9AWAMsu2AvgoJoGIyFGpPh8mjhhg2165dh1ar1yw19dzV/6IpatX25534ciBSPP7YpKRiBz3g5r2z2bf/Q13KS8+BiCKExc101m/+erzUHssDPTW6y/ZHp/iMzApRFFBRB6jxH4Xr92EVwCI9XpUYYjINXmZ6fj9wF627Z/N/w7ta379tN+hZjU++Z/9ZOE/Du6DjlkZMc1IRA5SeCOcw8IrAEpnfA1geTR5iMg9Vx48NGT79x/+Oqj33Xuh/1Y093ohEXlKLWC8E86BYRUAO5YSfCWaRETJqmpbHRZWbXJ1Ra0heW1w+D6dbNuff/NNtGmoQW7DZrz49lu2xx3RoxOGdbR/tTDWBMDCqk2o2sZ5x0QtInhzx9y9ZvnDv6r1CmBMbGkmomSzcvNWFMx6H6/8vBQA0CU7Ew+eeChO2re7K/e/bPRgvLtkZZNtIoKN334CiIWgZf+qsJsL/8z6aQkmvfIBVtRs/9t10r7dUXbSGHTi4weiCEjYH9bD38+zptUcAGFVFUTJzhLB7597a1fnDwCVNVtwytNv4P4vvnMlw8n99kGv3Gzb9qdeegFPvWw/+a9XbrZrxcrDX/+I0555c1fnDwCzf1qKM559E8EIdjIkSnICH8Le+CPsAkDddVctBG+3LBNRcnl/6Sp8sHTVXl8XAFNe+wgVc39wPINPKUwZZf/8vrqmBtU1Nbbtl4waDF+IDYZipWLuDyiY9T6sJjr6T5avwUfL7F9PJKLfmKvMirDn64U/AgAACi9HHIcoCS2utu9YLRFMnP2BK0XAhOH9kJOaEvF52SkBnD/MfovhWKmY+wMmzv6gyc5/p0UhvpdEtDs1K5KjIysADPUCgMaIziFKQoPz2oRsd6sIyE4JYPzwfhGfV7B//xYVDpEIp/MHtk9oJKIwGMHnIjo8koOVWbYOgg8iS0SUfEZ0aoczB/YMeYwlgsJZ7zs+J+CSUYMiGsr3KYWLRtrvKRALD3/9Y1id/7iBvTDcxbcQiOLYz8qcEdHuvZGNAAAA1L8jP4co+Txy6hE4LMSreMD2OQEXv/qho0VAj9bZOKXfPmEff2r/0JMHo/Xw1z/aPvPf3UFdO6Di5DGO5SBKKErNjPSUyAsAn/85ACG3GCQiIDPgx6tnH+eJIiCSxXycfPUvks7/9XOOQyuHH0MQJQyFiD+cR1wAKPP+VYB8Gul5RMnIK0XAYft0wsjO7Zs9bv9O7TCme0dHMrDzJ3LMYphlcyM9qQWPAAAInm3ReURJyCtFwMWjmn+u79Syv+z8iZykZu5YsTciLSsAgsYzAPbeVJyImuSFIuCPg3sjM2C/+GdGwI8/DOod8/uy8ydymCFPtui0lpykbilbCcg7LTmXKFnpLgIChoF+7Vrbtvdv1xopvpZ9JrDDzp/IcT8os/zrlpzY8t92US2qOIiSme4iYHBebovaWmLGXHb+RI4TPNHSU1teAPjSngNQ2+LziZKUziIgYNj/yodqi9SMuT+icDY7fyLHifFMS09t8W+8Mu/ZBFGvtfR8omSmeyTASez8iVzziZr60M8tPTm6kt+Hx6I6nyiJJWIRwM6fyE3yeDRnRznm13k2IHtveUZEYUmkIoCdP5Gr6tGQ+nQ0F4iqAFCm2Qiop6K5BlGyS4QigJ0/kdvUC+rW+9ZHc4XoZ/0Y1sNRX4MoycVzEcDOn0gH+We0V4i6ANi++5B8Ee11iJJdPBYB7PyJtKjE99Vzor1IjN77MTgKQBQD8VQEsPMn0kUeUTNnRr0ab2wKgDo8CWBLTK5FlOTioQhg50+kjcCQR2JxoZgUAOq2so0AopqNSES/8nIRwM6fSKvXlTljQSwuFLulvwzcG7NrEZEniwB2/kS6yUOxulLMCoAdmxF8HqvrEdH2ImDWWb/DgV3zQh4nAKa89hHeXbLSsSyzfloSVud/YNc8dv5EzlgOo+srsbpYbLf+EjwY0+sREVqlpuCNc45vtgiwRHDdW87V4FPfnxtW5//GOcez8ydygqB8+/o7sRHbAsCnngZQFdNrElHYRcC3q6NaFySkeWtC/2qz8ydyVCMs34xYXjCmBYAyy7YCqiKW1yTSaUtDI2b/tBRvLarEmi16N78Mpwjo0Trbsft3z8mybRvRqR1ePVv/sP+aLbV4a1ElZv+0FFsbYvZBicgLZqppD1bG8oL+WF4MwPbJgBYud+TaRC564YfF+POL76CmvgEAoAAM7dAWY3t1wTG9umBM947ICLj7Y76zCDj2idfwyfI1e7VfduBgx+6dP7wfrnzz072+rvOT/9aGRry/dBXe/KUSc36pxLer12PnQ4rslAAeO/1InNpvH9dzEcWcqLtjfUkV6wsCgBQXPAtgnBPXJnLDL1U16Hffs2i0LNtj/IaB/Tq0wTG9uuCYnl1weI9OCBixfapmp6a+AZe/8TEenvsjBECqz4erDh6KkiMPCPlLnT/rPcyY+2OTbROG90PFyYfZnisApn/wNW5+9yvUBYNQAMYP74e7jj0I2SmBaP7vhM0SwdxV6zHnl0rMWVSJD5auwrZG+/VQAoaBHy76PXrlOjcyQuQ8+ViVVBwc66s68/FFrLuhDBYAFLce+eankJ0/ADRaFr5cuQ5frlyH2z78Bm3SU3FUz844pmcXjO3V1dFOJzslgIqTD8Nff3cgllRvxr5tc5Dm9zl2P2D7p4XrDh2Gyw8cgp/Wb8Q+rbOQ48Kn/oVVm3Z1+G8vWoENtXVhn9tgWXjkm59QcsQIBxMSOUzU3524rCMFgCqd8aEUF3wGYJQT1ydy2vqt2yI+Z0NtHZ77bhGe+24RAKBXbvauYuConp3RJj011jGRk5qCoR3axPy6oaT5fY7ec33tNry9aMWuTv+XqpqorlcVQcFA5EGVWK1ecOLCTj7A/AeAxx28PpFjDuneIeqFdX6pqkFZ1Q8o++oHGEpheMe2ux4XHNq9o+Of2ONFo2Xhm9UbdnX47yxe2ezoSyQO7d4xZtcicp2of6iysgYnLu1cAfB99dMY0PpmAL0duweRQ84c0AvlPX7AO4tjs7COJfKbxwUZAT/GdO+IY3p1wdheXTC0Q1tnJuR4kAD4ZtV6zFlUiTd/qcT7S1ahttGZGftH9eyM0/v3cOTaRC7YhHrEbOW/PTlWAKiZM4NSVPh3KLnHqXsQOSXFZ+Dls47F9A++xtPzF0Y9DL2nrQ2NeGPhcryxcDkAIC8zHUf37IyxvbrimF5d0K1VZkzvp9vSjZsxZ9H2mfpvLVrh+CuVvXKzUbB/f0wZNRgpPncmZhI54L4de+04wtl3mHx4GBaKAbR39D5EDshOCWDaUSMx7aiR+KWqZlcH9vaiFVhfG/kcgVDWbKnFU/MW4ql5CwH8On/gmB2vHOamxX7+gJO2NDTi42Wrd33Pvly5ztH7ZacEMLprHo7p2QUn79sdA9vnOno/IhfUoVE5+gHa8VFHKS4sAqTE6fsQuWXncP7OZ9YfLl2NumDUW3Pb8hsGDunWAVceNBQn7ds9qmtF8xpgOGb9tAR3fPQtPl6+JqbP8feU6vPhkO4ddkyy7IL9O7WDoZLlIQolBYUH1c3lk528hfOrmBjB+2AZVwHgi7iUEAylMLJze4zs3B7XHTps12I0c37Z/kx798VoYqHRsvDukpV4d8lK3H/CIZh8wMAYXj127v18Pqa89pEj11YA9uvYdteoiI5FmIhcFETQ+JvTN3H8N0iZMzZIceGDgFzl9L2IdMgI+HFs7644tndXAMDardvwzuLtr7G9sXA5lmzcHLN7XTPnM/x5v3091/ltbWiM+UZEHbMydk2UPLFvN3TJTqx5EUS2lDyjpj70s9O3ceeviIHbYWEyAPvFxIkSRPuMNIwb2AvjBvYCAPy4fuOO0YHleGfxSmysq2/xtWvqG/C/NRswukvoTYHc9s3q9dhcH92bSjmpKTiiR6ddEyH7tc2JUTqiuGJBya1u3MiVAkCZZevkpoIyCK5w435EXtKvbQ76tc3BRSMHotGy8PmKtbvWrv9k+Ro0RPis3IsTAtump0V8TsAwcGDXvF2vQo7s3B5+l5ZSJvKwZ5Q5Y54bN3JvHLFBbodfTQKQ4do9iTzGbxg4qGsHHNS1A4oP2x+b6xvwzuKVu2bLz18besvdQ7t3xL4e/GS8b9scHNKtAz5ctjrkcYPa5+5aDOmIHp2Q5dIeAkRxwoJh3eLWzVwrANQtFauluOAhAJe7dU8ir8tKCeCkfbvvmt2/ombrrmJgzi+VWLl5665jR3Zuj2fPPFpX1GY9e+YxOPWZ/+CLFWt3fa1TVsauVxmP6dkFnbNZ/xPZUnjWrU//gNtb9hqB22E1TARHAYia1Dk7A38a2hd/GtoXADBvTRV+3rARXbIzMbJLe0+vFtg5OwOf5Z+GzyrXYEXNVvRtk4PBeXwfnyhMQSij1M0buloAKPP+VVJccA+Aa9y8L1G8GpyXG1edqAI8N0GRKC4oPKHMh6LbgCRC7s+4MRqmA9jg+n2JiIi8qQFB5fqCea4XAMp8pBoif3X7vkRERN6kytTUsoVu31XPaiK1dXcjI3UKoLhPZxxavaUWyzdt0R2DWmDdVvs9DNZt3eb4mv3kjK6tMtEhM113DGqZWgQNV97735O2OUVSVHgxdwqMLx8tW438We/h+3XVuqMQ0R4Gts9FxcljcFDXDrqjUGRuVSXl1+u4sb5VN3xVZQAWaLs/RWRxdQ2Oe+I1dv5EHvXd2ioc98TrMV16mpwm61Hvv0PX3bUVAMqcWQ9D+DZAnCj76gfURLnUKxE5a1NdPcq+/F53DAqbullNfyD06l8O0rrupjIrngfwvs4MFJ7vmlmhjoi8obnVJMkr1I9YpR7UmUD/wttiXQrAuY3DKSYiXa+eiPTg72qcMORqVVamdVhVewGgSmfMhZKndecgIiJyheAdZZa/rDuG9gIAANAo1wOo1R2DiIjIYRZ86i+6QwC61gHYg5o2Y4kU598GKFN3ForcBeP+gM299tMdgyhpZP3yDf458xndMahlypVZ9pXuEIBHCgAAQE327cje/GcAPXVHocj4A37UKp/uGERJo3XAO3+6KSJVMNSNukPs5I1HAADUXXfVAvDEsAgREVHMCW5UZplnltv0TAEAAKqk/AUAr+nOQUREFFtqHnxdynSn2J2nCgAAgBW8HEC97hhEREQxIhDrQmWajbqD7M5zBYCa+vCPUJiuOwcREVFMKJmhSis8t+id5woAAICqngbgO90xiIiIoiOrUBe4WneKpniyANixT8AEcIVAIiKKZwam6FzvPxRPFgAAoMyKT6CgdZ1kIiKiKLyizIrndIew49kCAACg0q4D1DLdMYiIiCK0CYZM0h0iFE8XAMq8ZxMMy9PfQCIior0IrlFmxXLdMULxdAEAAMqseBVQXPOSiIjihHzstXf+m+L5AgAAYOBiAJ5ZPYmIiMhGHQxfvjJNz09ij4sCYPvSieLJ1yiIiIh2EUxV5kNx8Rp7XBQAAKBKKv4JwX905yAiIrLxP/iqb9cdIlxxUwAAAEQmAdikOwYREdEeGmAY45U5M26Wso+rAkBNrVgE4GLdOYiIiPZwkzIf+kJ3iEjEVQEAAKqk/DEoeVJ3DiIioh3ex/fxM/S/k193gBbZZlyIVDkYQA/dUQiACPwQ3SmIkofw981DqhG0zlMzZwZ1B4lUXBYA6rayjWIWngdL3gHg050n2ZU/9SQADsoQUTKSC9W0GUt0p2iJuHsEsJMyyz4AhNsGExGRJvIvVVLxlO4ULRW3BQAAwOhqAvhEdwwiIko6i2CkX6I7RDTiugBQptkIS50LoEZ3lkTnN+L6R4UoafB31RWNEOMcZd4T16+lx/1PippathCQy3XnSHQD2+XqjkBEYRiS10Z3hCQgU1XpQx/rThGtuC8AAECVVMzghkHOmjiiP7JTArpjEFEImQE/Lhi2r+4Yie5DGF2n6Q4RCwlRAAAAjOCFABbrjpGoerTOxitnH4c+bVrpjkJETejbJgevn3M8eufyd9RBG2D4zlWm2ag7SCwo3QFiSYom7gdlfQQgQ3eWRLZ042as3bpNdwwi2qF9Rhq652TpjpHoLAAnqZLy13QHiZWEKgAAQIryz4VSj+nOQUREiUTdqErKEmLof6eEKwAAQIrz7wfUZN05iIgoEcgslFScqpBYS54mzhyA3a0yLgXwge4YREQU935GnXFeonX+QIIWAKqsrAFGYByAlbqzEBFR3NoCwzpD3Va2UXcQJyRkAQAAyrx/FQycCaBBdxYiIopHMkGZM+bpTuGUhC0AAECZ5R9BcK3uHEREFGcU/qZKKhJ6fZmELgAAQJWW/w0A3wogIqJwfYSVKuE/PCZ8AQAAMAIXApivOwYREaj5lIUAAAwLSURBVHleJRrlDFVWlvCPj5OiAFDm/ZthyckAVuvOQkREnrUVov5P3VKRFH1FUhQAAKCmViyCYZwEYIvuLERE5DlBQM5WpWWf6g7ilqQpAABAmQ99AQNnAQjqzkJERJ5yuSqpeEl3CDclVQEAAMosnw3B1bpzEBGRV8hfVUn5PbpTuC3pCgBg15sBSfcvm4iI9iCYje83XqM7hg5JWQAAAL6vvhxAUg33EBHR7uQL1G47S82cmZSPhZO2AFAzZwZhqLMBJM2EDyIi2mURGnGSuvOxpJ0YnpC7AUZCri/sBL98DGAf3VmIiMgVG2FYhybyMr/hSNoRgJ3ULWUrYRgnAKjWnYWIiBzXABj/l+ydP8ACAACgzIe+A9QZAGp1ZyEiIscEIThXlTz0lu4gXsACYAdVUvZfGOo0AHW6sxARUcwJgMmqtPxZ3UG8ggXAbpRZ9h8AfwTQqDsLERHFkrpKlZSX607hJSwA9qBKyl8AMB6ApTsLERHFxPWqpOyvukN4DQuAJqiS8scgKMD2ISMiIopbMk2VlN+qO4UXJf1rgKFIccGlAP6uOwcREbWAwr3q5vIpumN4FUcAQlAl5XcD6mbdOYiIKFLyL6gul+pO4WUcAQiD3FRwGzcQIiKKG/+G0eUsZZqc0B0CC4AwCKBQnH8foCbrzkJERCEIXsZqdaYqK2vQHcXr+AggDAoQGF0vhlJlurMQEZENwcuoTvs9O//wcAQgAjtGAu4A1F90ZyEiot2pZ7AK57HzDx9HACKgAFElFVcCuFZ3FiIi2kGpx2F0Ppedf2RYALSAKim/DZCrwXUCiIj0UrgfqvOfOeEvcnwEEAUpLpwIyP1gIUVEpMNtqqScI7ItxAIgSlJUeDaU/AuAX3cWIqLkIaYqqeA6LVFgARADYhacAgvPAkjVnYWIKMEJRK5QpRVcpTVKLABiRMz8E2Cp5wCk685CRJSggoBMVCUVM3QHSQQsAGJIzPyjYKkXAWTrzkJElGDqIPiTKi1/VneQRMECIMbEnDAYlvEKgO66sxARJYgqGHKGMive0R0kkbAAcIBcX9gJfpkFYITuLEREcW4RLDlRTa34XneQRMPX1xygbilbCSNwBASzdWchIopjn6FRDmLn7wyOADhIxo3zYUDu3YBcpDsLEVGceQGGOleZZVt1B0lULABcIMUFlwL4GzjiQkTUPCX/gOp6uTJNS3eURMYCwCVi5p8BSz0OviZIRGQnCFGXqdKye3UHSQYsAFwkZv6BsNRLAPJ0ZyEi8pgtgPVHVTJjlu4gyYIFgMvEnNAHlm82IP10ZyEi8ohKiJyqSiu+1B0kmfCZtMuUOWMBtjWOhOA53VmIiDzgfRiBA9j5u48jAJoIoFBccAmAO8GNhIgoGSlVhpW4WJWVNeiOkoxYAGgmZv4RsNTTADrozkJE5JJaQE1WJWX/0h0kmbEA8AAx87vu2EhotO4sREQOWwBRZ6jSsv/pDpLsOAfAA5RZsRz/3979x1pd13Ecf74/5164EtCNJIMrUokg0hrGkn4oltVWa2QrccuVcS+XQ8oUHUoBF/rKhaU4owkkXC6XSWHTO2pz6XK2LIrCFs4mcS3RyQ8LSb2ADoV7z/fdH/fmbCXey/3x+Z5zXo9/YPzDc+Pe833xvd8f7VWXY94cu0VEZAA9ROj4mA7+2aAzABnjy+qvxWwDel6AiJQOB1YTapbo4T7ZoQGQQZ7kP0rq24EPxG4REemjV4BrbMWmR2KHyH/TjwAyyJKmJwi56TgPx24REemDPxBy03TwzyadAcgwB2NZ/VzM1gDDYveIiPRQJ3AXh22ZbvHLLg2AIuAN9ZMJYRv4xbFbRETewf7ut/j9PnaInJ5+BFAEbGVzG+1DPwHcAegCGhHJqlZCx1Qd/IuDzgAUGV8+77OQ3gvUxG4REel2DJhvKzZtix0iPacBUIQ8yZ9N6s3AlbFbRKTc+R8J6TcsaXkudon0jgZAEet+ZsB6YHjsFhEpO51gq2hrb7TW1kLsGOk9DYAi5w11kwi5FuCTsVtEpGw8RQh1lmz8c+wQOXMaACXgLbcL3gmMjN0jIiWrA/gB7VXfs7VrT8aOkb7RACghviQ/hhzrMP9q7BYRKTk7CSFvyca9sUOkf2gAlCBfPmcmhHvQnQIi0nfHgeWEmrV6jn9p0QAoUZ7MrsaH3IH7XPTvLCJn5iEKndfZqi0HY4dI/9OBocR5Mm8GaboJmBi7RUSKxou4L7LG5q2xQ2Tg6EmAJc6SjTt4dfhUup4iqFt1ROR0HPgxHUOm6OBf+nQGoIx4MncqKWuBS2O3iEjm/AX3G6yx+XexQ2RwaACUoe6LBNcB58VuEZHo2oHbCDXrLUk6Y8fI4NEAKFN+yzffxbCzbgX/LjA0do+IDLoU2EbI3WLJhiOxY2TwaQCUOW+om4TlVmN8OXaLiAwS5zfkbKElTU/ETpF4NAAEAF+e/wxwF/jFsVtEZMA8A7bUVjS1xg6R+DQA5E0OxvL8VeB3AuNj94hIv3kFWE171Q/1CF/5Dw0A+R+e5IdRSG/C7FagOnaPiJyxE5jfzcnK1Xb7Pe2xYyRbNADkbfmiuhFU5a4HlgIjYveISI91YLYF67zNkpZ/xI6RbNIAkHfki2tHU1mxELgJ3TEgkmUpsJ2QLrFk877YMZJtGgDSY95Q/0FyLMHtW0Bl7B4ReVOK8QAWGvW2PukpDQDpNU/y5+HpQtzyQFXsHpEyluI8TI5llmx6MnaMFBcNADljvnTOeHJhMVALDIndI1JGCpjfT4GVtrK5LXaMFCcNAOkzX1J/DhXhOvAF6K4BkYF0CriftLDKVrb8LXaMFDcNAOk3ntwwkvSNWmARMDZ2j0gJeRXzLXRWrLZVG16IHSOlQQNA+p3ffPNZDH+tFmMBMDF2j0jxsoM468gN3WDJ2uOxa6S0aADIgPEkCfDCFRRYgPEl9PUm0lO7cb+bF8NPrampI3aMlCZ9IMug8GTuRNzn41YPDIvdI5JBXVf0k95ujZt3xo6R0qcBIIPKk9nVFCquxuxGYErsHpEM+CewlWA/sqTpQOwYKR8aABKNJ/lLSf1G4CvowUJSXlKcX2PWRBj7c0uSzthBUn40ACQ6T+rGklbUgs8GJsTuERlAh8DvJaQtlrQ8FztGypsGgGSKL6ufRgh53L+OXkAkpeEkzqOYbdX/9iVLNAAkkzy5fjjpqVm4XYsxAwixm0R6aRf4TzhVeZ9exStZpAEgmedLv11DrnAVMAv4VOwekdNoA3uA4PdZsunvsWNETkcDQIqKJ/kLSdNrIFwNPil2jwjwPFhr90FfL+SRoqEBIEXLk7oPkeZmojMDMviex/xBLLSSNO008NhBIr2lASAlwRvmXYD51zC/ErgEXTMg/cvBngQexNlujU1PxQ4S6SsNACk5vnj+e6nsuAJ8JjATvaFQzszrODsxfkGh82e2asvB2EEi/UkDQEqaJ7OGkI66DEu/gPN54CPo617e3tPAowT/JcdGPGZr1rweO0hkoOiDUMqKL64dTWXlpzE+h/NF8HGxmySql4DHcP8VqT9iqzbvjx0kMlg0AKSseUP9ZEKYgaUzcLscqIndJAPqCM4OjB0E/y2cu8eSJI0dJRKDBoDIW3hD/nzML8NsBvh04EJ0QWExewbYBbaTNN1hK5vbYgeJZIUGgMhp+Hfy72ZoegmEj3cPgunA2bG75P86BvwJfBeExwk8bknTS7GjRLJKA0Ckl7peXmTTIFxE1yuNpwGT0ffTYGoH9mK+m5TdYLvJ1bTpdL5Iz+kDS6QfeDJnFFR8mEJ6EYEpuE8GpoC9P3ZbcfOXwfZgtJHaX8mle6FijyUbjsQuEyl2GgAiA8iTOaMoVEyCwgUYEzDOx20CXa89HhW7LyOOAfswngXbh6f7CLlnwZ7WgV5k4GgAiETiyexqCkPGkfPxpDYO41zcx4GPh3AO+BhgZOzOPnoNOAwcxvwA2CFSO4gV9uMcorPqgH1//cuxI0XKkQaASIZ5MruKDhtNZRgD4X2kPhpCNaTvAasGqsGru38/jK7BUNH151QCw/uYcAI4CRwHOoGjwBvdvx7FaAeO4nYU0qPgRwj2L6g4DOkRS5pO9PHvF5EB8m8JV6Ff5Xns2wAAAABJRU5ErkJggg==
"""

class AutoFileWatcherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Laserman engraver uploader & monitor")
        # Расширили окно: 500 (левая панель) + 400 (холст) = 900 точек в ширину
        # Высота увеличена до 470, чтобы холст 400х450 красиво вписался с отступами
        self.root.geometry("960x510")
        self.root.resizable(False, False)
        
        # Перехват события закрытия окна (крестик) -> сворачивание в трей
        self.root.protocol('WM_DELETE_WINDOW', self.hide_window)
        self.root.bind("<Unmap>", lambda e: self.hide_window() if self.root.state() == 'iconic' else None)
        
        self.set_embedded_icon()
        
        if not self.load_config():
            self.root.destroy()
            return
            
        self.last_mtime = None
        self.is_watching = True
        self.tray_icon = None
        
        # Хранилище для отрисовки траектории резки (чтобы соединять точки линиями)
        self.last_canvas_x = None
        self.last_canvas_y = None

        self.create_widgets()
        self.create_tray()
        self.start_automatic_watching()
        
        # Запуск фонового потока мониторинга резки через WebSocket
        self.start_cnc_monitoring()
        #self.send_message_to_telegram("Запуск")
        
    def load_config(self):
        config = configparser.ConfigParser()
        if not os.path.exists(CONFIG_FILE):
            config["Settings"] = {
                "file_path": r"C:\_tocut\cut.gc",
                "success_sound": r"C:\Windows\Media\notify.wav",
                "error_sound": r"C:\Windows\Media\Windows Proximity Connection.wav",
                "window_geometry": "920x470+200+200",
                "TELEGRAM_TOKEN": r"",
                "TELEGRAM_CHAT_ID": r""
            }
            config["Devices"] = {
                "Laserman гараж (192.168.1.97)": "192.168.1.97",
                "Laserman дом (192.168.1.100)": "192.168.1.100"
            }
            try:
                with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                    config.write(f)
                filename_only = os.path.basename(CONFIG_FILE)
                messagebox.showwarning(
                    "Конфигурация создана", 
                    f"Файл настроек '{filename_only}' не был найден.\n"
                    f"Создан шаблон в папке с программой. Настройте его и перезапустите приложение."
                )
            except Exception as e:
                messagebox.showerror("Ошибка записи", f"Не удалось создать файл '{CONFIG_FILE}':\n{e}")
            return False
            
        try:
            config.read(CONFIG_FILE, encoding="utf-8")
            self.file_path = config.get("Settings", "file_path")
            self.success_sound = config.get("Settings", "success_sound")
            self.error_sound = config.get("Settings", "error_sound")
            self.TELEGRAM_TOKEN = config.get("Settings", "TELEGRAM_TOKEN")
            self.TELEGRAM_CHAT_ID = config.get("Settings", "TELEGRAM_CHAT_ID")
            # Считываем сохраненные размеры и координаты окна
            geom = config.get("Settings", "window_geometry", fallback="960x510+200+200")
            # Проверяем, чтобы размер оставался жестко 920x470, но менялись только координаты (+X+Y)
            if "+" in geom:
                coords = geom.split("+", 1)[1]
                self.root.geometry(f"960x510+{coords}")
            else:
                self.root.geometry("960x510")
                

            self.devices = dict(config.items("Devices"))
            if not self.devices:
                raise ValueError("Секция [Devices] пуста или отсутствует.")
            return True
        except Exception as e:
            filename_only = os.path.basename(CONFIG_FILE)
            messagebox.showerror("Ошибка конфигурации", f"Не удалось прочитать файл '{filename_only}':\n{e}")
            return False

    def save_window_position(self):
        """Сохраняет текущие экранные координаты окна в INI-файл перед выходом."""
        try:
            config = configparser.ConfigParser()
            if os.path.exists(CONFIG_FILE):
                config.read(CONFIG_FILE, encoding="utf-8")
                # Получаем строку вида '920x470+X+Y'
                current_geom = self.root.geometry()
                config.set("Settings", "window_geometry", current_geom)
                with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                    config.write(f)
        except Exception as e:
            print(f"Не удалось сохранить позицию окна: {e}")

    def set_embedded_icon(self):
        try:
            clean_data = "".join(ICON_DATA.split())
            self.icon_bytes = base64.b64decode(clean_data)
            self.icon_img = tk.PhotoImage(data=self.icon_bytes)
            self.root.iconphoto(True, self.icon_img)
        except Exception as e:
            print(f"Не удалось загрузить встроенную иконку: {e}")
        
    def create_widgets(self):
        # Левый контейнер для элементов управления и прогресс-баров
        left_frame = tk.Frame(self.root, width=500)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=10, pady=10)
        left_frame.pack_propagate(False) # Фиксируем ширину 500
        
        frame_top = tk.Frame(left_frame)
        frame_top.pack(fill=tk.X, pady=(0, 5))
        
        lbl_device = tk.Label(frame_top, text="Устройство:")
        lbl_device.pack(side=tk.LEFT, padx=(0, 5))
        
        display_names = [name for name in self.devices.keys()]
        self.device_combo = ttk.Combobox(frame_top, values=display_names, state="readonly")
        self.device_combo.current(0)
        self.device_combo.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.device_combo.bind("<<ComboboxSelected>>", self.on_device_changed)
        self.update_current_cnc_ip()        

        # --- СЕКЦИЯ ПРОГРЕССА ЗАГРУЗКИ ---
        lbl_up_title = tk.Label(left_frame, text="Загрузка файла на станок:", font=("Arial", 9, "bold"), anchor="w")
        lbl_up_title.pack(fill=tk.X, pady=(5, 0))

        self.progress = ttk.Progressbar(left_frame, orient="horizontal", mode="determinate")
        self.progress.pack(fill=tk.X, pady=2)
        
        self.lbl_status = tk.Label(
            left_frame, 
            text="Статус: Запуск мониторинга файла...", 
            fg="green", 
            wraplength=480, 
            justify=tk.CENTER
        )
        self.lbl_status.pack(fill=tk.X, pady=2)

        # --- СЕКЦИЯ ПРОГРЕССА РЕЗКИ ---
        ttk.Separator(left_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        
        lbl_cnc_title = tk.Label(left_frame, text="Выполнение резки лазером:", font=("Arial", 9, "bold"), anchor="w")
        lbl_cnc_title.pack(fill=tk.X, pady=0)

        self.cnc_progress = ttk.Progressbar(left_frame, orient="horizontal", mode="determinate")
        self.cnc_progress.pack(fill=tk.X, pady=2)

        self.lbl_cnc_status = tk.Label(
            left_frame,
            text="Резка: Ожидание запуска...",
            fg="blue",
            wraplength=480,
            justify=tk.CENTER
        )
        self.lbl_cnc_status.pack(fill=tk.X, pady=2)
        
        # --- ПРАВАЯ СЕКЦИЯ: ХОЛСТ CANVAS 400x450 ---
        right_frame = tk.Frame(self.root)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Создаем Canvas черного цвета с белой рамкой для наглядности резки
        self.canvas = tk.Canvas(right_frame, width=440, height=490, bg="black", highlightbackground="#333333")
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Текстовая подложка на холсте
        self.canvas.create_text(200, 225, text="Визуализация резки", fill="#444444", font=("Arial", 14, "bold"), tags="placeholder")
        self.root.after(0, self.visualize_gcode_file)

    def on_device_changed(self, event):
        """Срабатывает при ручном переключении станка пользователем."""
        self.update_current_cnc_ip()

    def update_current_cnc_ip(self):
        """Безопасно сохраняет IP-адрес в текстовое поле, доступное для чтения потокам."""
        selected_name = self.device_combo.get()
        self.current_cnc_ip = self.devices.get(selected_name, self.devices.get(selected_name.lower(), "192.168.1.97"))

    def draw_cnc_point(self, cnc_x, cnc_y):
        """
        Получает физические координаты от станка, автоматически 
        масштабирует их и рисует ТЕКУЩУЮ позицию лазера зеленым цветом.
        """
        self.canvas.delete("placeholder")
        
        # Если масштаб еще не рассчитан, используем базовый
        scale_x = getattr(self, 'scale_x', 1.0)
        scale_y = getattr(self, 'scale_y', 1.0)
        min_x = getattr(self, 'min_x', 0.0)
        min_y = getattr(self, 'min_y', 0.0)
        
        # Перевод координат станка в пиксели холста с учетом вычисленного масштаба
        screen_x = 20 + int((cnc_x - min_x) * scale_x)
        screen_y = 470 - int((cnc_y - min_y) * scale_y)
        
        screen_x = max(0, min(440, screen_x))
        screen_y = max(0, min(490, screen_y))
        
        # Соединяем след движения лазера зеленой линией
        if self.last_canvas_x is not None and self.last_canvas_y is not None:
            self.canvas.create_line(self.last_canvas_x, self.last_canvas_y, screen_x, screen_y, fill="#00FF00", width=2, tags="laser_track")
            
        # Рисуем яркую точку текущего положения
        self.canvas.delete("current_laser_spot")
        self.canvas.create_oval(screen_x-3, screen_y-3, screen_x+3, screen_y+3, fill="#FF0000", outline="#FFFFFF", tags="current_laser_spot")
        
        self.last_canvas_x = screen_x
        self.last_canvas_y = screen_y

    def visualize_gcode_file(self):
        """
        Парсит файл cut.gc, вычисляет масштаб и полностью отрисовывает 
        весь шаблон траектории на холсте перед началом резки.
        """
        if not os.path.exists(self.file_path):
            return
            
        # Шаг 1: Чтение и первый проход для поиска габаритов (Bounds)
        lines = []
        try:
            with open(self.file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
        except:
            return

        all_points = []
        curr_x, curr_y = 0.0, 0.0
        is_absolute = True # По умолчанию G90
        
        # Регулярные выражения для поиска команд движения и параметров
        g_cmd_pattern = re.compile(r'(G0[0-3]|G1|G[01])')
        x_pattern = re.compile(r'X([\d.-]+)')
        y_pattern = re.compile(r'Y([\d.-]+)')
        
        for line in lines:
            line = line.strip().split(';')[0] # Убираем комментарии
            if not line:
                continue
                
            if 'G90' in line: is_absolute = True
            if 'G91' in line: is_absolute = False
            
            has_g = g_cmd_pattern.search(line)
            match_x = x_pattern.search(line)
            match_y = y_pattern.search(line)
            
            if match_x or match_y or has_g:
                nx = float(match_x.group(1)) if match_x else (0.0 if not is_absolute else curr_x)
                ny = float(match_y.group(1)) if match_y else (0.0 if not is_absolute else curr_y)
                
                if is_absolute:
                    if match_x: curr_x = nx
                    if match_y: curr_y = ny
                else:
                    curr_x += nx
                    curr_y += ny
                    
                all_points.append((curr_x, curr_y))

        if not all_points:
            return
            
        # Находим минимальные и максимальные точки для масштабирования
        xs = [p[0] for p in all_points]
        ys = [p[1] for p in all_points]
        self.min_x, max_x = min(xs), max(xs)
        self.min_y, max_y = min(ys), max(ys)
        
        dx = max_x - self.min_x
        dy = max_y - self.min_y
        
        # Вычисляем коэффициенты масштабирования под размер холста (минус отступы 40 пикселей)
        self.scale_x = 400.0 / dx if dx > 0 else 1.0
        self.scale_y = 450.0 / dy if dy > 0 else 1.0
        # Сохраняем пропорции по меньшей стороне
        chosen_scale = min(self.scale_x, self.scale_y)
        self.scale_x = chosen_scale
        self.scale_y = chosen_scale

        self.scale_x = 1
        self.scale_y = 1
        
        # Шаг 2: Второй проход — отрисовка подложки траектории на холсте
        self.canvas.delete("all")
        curr_x, curr_y = 0.0, 0.0
        is_absolute = True
        last_sx, last_sy = None, None
        curr_power = 0
        
        s_pattern = re.compile(r'S(\d+)')
        
        for line in lines:
            line = line.strip().split(';')[0]
            if not line: continue
            
            if 'G90' in line: is_absolute = True
            if 'G91' in line: is_absolute = False
            
            match_s = s_pattern.search(line)
            if match_s:
                curr_power = int(match_s.group(1))
                
            match_x = x_pattern.search(line)
            match_y = y_pattern.search(line)
            has_g = g_cmd_pattern.search(line)
            
            if match_x or match_y or has_g:
                nx = float(match_x.group(1)) if match_x else (0.0 if not is_absolute else curr_x)
                ny = float(match_y.group(1)) if match_y else (0.0 if not is_absolute else curr_y)
                
                if is_absolute:
                    if match_x: curr_x = nx
                    if match_y: curr_y = ny
                else:
                    curr_x += nx
                    curr_y += ny
                
                # Переводим в координаты экрана
                sx = 20 + int((curr_x - self.min_x) * self.scale_x)
                sy = 470 - int((curr_y - self.min_y) * self.scale_y)
                
                if last_sx is not None and last_sy is not None:
                    # Если мощность > 0 — рисуем темно-серым (траектория резки), если S0 — синим (холостой ход)
                    color = "#FFFFFF" if curr_power > 0 else "#000000"
                    width = 1 if curr_power > 0 else 1
                    self.canvas.create_line(last_sx, last_sy, sx, sy, fill=color, width=width, tags="gcode_preview")
                    
                last_sx, last_sy = sx, sy

    def clear_canvas(self):
        """Полная очистка холста и сброс трекера путей."""
        self.canvas.delete("all")
        self.last_canvas_x = None
        self.last_canvas_y = None
        self.canvas.create_text(200, 225, text="Визуализация резки", fill="#444444", font=("Arial", 14, "bold"), tags="placeholder")

    def create_tray(self):
        """Создает иконку в системном трее Windows."""
        try:
            pil_image = Image.open(io.BytesIO(self.icon_bytes))
        except:
            pil_image = Image.new('RGB', (16, 16), color='green')

        menu = (
            item('Развернуть', self.show_window, default=True),
            item('Выход', self.quit_application)
        )
        self.tray_icon = pystray.Icon("laserman_uploader", pil_image, "Laserman Uploader", menu)
        threading.Thread(target=self.tray_icon.run, daemon=True).start()

    def hide_window(self):
        self.root.withdraw()
        self.show_balloon("Программа свернута", "Мониторинг файлов и резки продолжается в системном трее.")

    def show_window(self):
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()

    def show_balloon(self, title, message):
        if self.tray_icon:
            self.tray_icon.notify(message, title)

    def quit_application(self):
        self.is_watching = False
        self.save_window_position()
        if self.tray_icon:
            self.tray_icon.stop()
        self.root.destroy()
        sys.exit(0)

    def start_automatic_watching(self):
        if not os.path.exists(self.file_path):
            messagebox.showerror("Ошибка при старте", f"Целевой файл не найден:\n{self.file_path}\n\nПриложение будет закрыто.")
            self.quit_application()
            return
            
        self.last_mtime = os.path.getmtime(self.file_path)
        self.lbl_status.config(text="Статус: Активен. Наблюдение за файлом...", fg="green")
        
        self.watch_thread = threading.Thread(target=self.watch_loop, daemon=True)
        self.watch_thread.start()

    def watch_loop(self):
        while self.is_watching:
            try:
                if os.path.exists(self.file_path):
                    current_mtime = os.path.getmtime(self.file_path)
                    if self.last_mtime is not None and current_mtime != self.last_mtime:
                        self.last_mtime = current_mtime
                        self.root.after(0, lambda: self.lbl_status.config(text="Статус: Файл изменен! Загрузка...", fg="orange"))
                        self.clear_canvas()
                        self.upload_file()
                        self.root.after(0, self.visualize_gcode_file)
                time.sleep(5)
            except Exception as e:
                self.root.after(0, lambda: self.handle_error(f"Ошибка в цикле проверки: {e}"))
                time.sleep(5)

    def upload_callback(self, monitor):
        percentage = (monitor.bytes_read / monitor.len) * 100
        # Потокобезопасное обновление через .after()
        self.root.after(0, lambda: self.progress.config(value=percentage))

    def upload_file(self):
        selected_name = self.device_combo.get()
        target_ip = self.devices.get(selected_name, self.devices.get(selected_name.lower(), "127.0.0.1"))
        url = f"http://{target_ip}/upload"
        
        def run_upload():
            try:
                with open(self.file_path, 'rb') as f:
                    encoder = MultipartEncoder(
                        fields={
                            'path': '/',
                            'myfile': (os.path.basename(self.file_path), f, 'application/octet-stream')
                        }
                    )
                    monitor = MultipartEncoderMonitor(encoder, self.upload_callback)
                    
                    response = requests.post(
                        url, 
                        data=monitor, 
                        headers={'Content-Type': monitor.content_type}, 
                        timeout=15
                    )
                    
                if response.status_code in (200, 201, 204):
                    self.root.after(0, lambda: self.lbl_status.config(text="Статус: Успешно загружено!", fg="green"))
                    self.show_balloon("Загрузка завершена", f"Файл успешно отправлен на {selected_name}")
                    self.play_sound(self.success_sound)
                else:
                    self.root.after(0, lambda: self.handle_error(f"Ошибка сервера ({response.status_code}): {response.text}"))
            except Exception as e:
                self.root.after(0, lambda: self.handle_error(f"Ошибка сети: {e}"))
            finally:
                self.root.after(3000, lambda: self.progress.config(value=0))

#        threading.Thread(target=run_upload, daemon=True).start()
        run_upload()

    def handle_error(self, error_msg):
        self.lbl_status.config(text=f"Статус: {error_msg}", fg="red")
        self.show_balloon("Ошибка отправки", error_msg)
        self.play_sound(self.error_sound)

    def play_sound(self, sound_path):
        if os.path.exists(sound_path):
            winsound.PlaySound(sound_path, winsound.SND_FILENAME | winsound.SND_ASYNC)
        else:
            winsound.MessageBeep(winsound.MB_ICONHAND)

    def send_message_to_telegram(self, message):
        #print("Отправка сообщения в Telegram...")
        try:
            payload = {"chat_id":self.TELEGRAM_CHAT_ID,"text":message}
            response = requests.post(f"https://api.telegram.org/bot{self.TELEGRAM_TOKEN}/sendmessage",data=payload)
            #print(f"https://api.telegram.org/bot{self.TELEGRAM_TOKEN}/sendmessage")
            #print(payload)

            if response.status_code == 200:
                #print("Сообщение успешно отправлено в Telegram!")
                return True
            else:
                #print(f"Ошибка Telegram API: {response.text}")
                return False
        except Exception as e:
            #print(f"Не удалось отправить сообщение: {e}")
            return False

    # --- ИНТЕГРИРОВАННЫЕ ФУНКЦИИ ИЗ СКРИПТА С ВЕБСОКЕТОМ ---

    def get_current_target_ip(self):
        return self.current_cnc_ip

    def send_cnc_command(self, plain_cmd: str, timeout: int = 3) -> str:
        ip = self.get_current_target_ip()
        params = urllib.parse.urlencode({"plain": plain_cmd, "PAGEID": ""})
        url = f"http://{ip}/command?{params}"
        try:
            with urllib.request.urlopen(url, timeout=timeout) as response:
                return response.read().decode("utf-8", errors="ignore")
        except Exception:
            return ""

    def send_heartbeat_cmd(self) -> None:
        ip = self.get_current_target_ip()
        params = urllib.parse.urlencode({"commandText": "?", "PAGEID": "1"})
        url = f"http://{ip}/command?{params}"
        try:
            with urllib.request.urlopen(url, timeout=3):
                pass
        except Exception:
            pass

    def delete_file_command(self, filename: str) -> Str:
        time.sleep(5)
        ip = self.get_current_target_ip()
        params = urllib.parse.urlencode({"path": "/", "action": "delete", "filename": filename, "PAGEID": "1"})
        url = f"http://{ip}/upload?{params}"
        try:
            with urllib.request.urlopen(url, timeout=3) as response:
                return response.read().decode("utf-8", errors="ignore")
        except Exception:
            return ""

    def get_cnc_websocket_config(self):
        html = self.send_cnc_command("[ESP800]")
        if not html:
            return None, None
        web_comm_pattern = re.compile(r"webcommunication:\s+Sync:\s+(\d+):([\d.]+)")
        match = web_comm_pattern.search(html)
        if match:
            return match.group(2), int(match.group(1))
        return None, None

    def get_cpu_temperature_fallback(self) -> str:
        html = self.send_cnc_command("[ESP420]", timeout=2)
        if not html:
            return "Н/Д"
        temp_pattern = re.compile(r"CPU Temperature:\s+([\d.]+)C")
        match = temp_pattern.search(html)
        return f"{match.group(1)}°C" if match else "Н/Д"

    def start_cnc_monitoring(self):
        """Инициализирует фоновый поток WebSocket-мониторинга."""
        self.cnc_thread = threading.Thread(target=self.cnc_monitor_loop, daemon=True)
        self.cnc_thread.start()

    def cnc_monitor_loop(self):
        sd_pattern = re.compile(r"\|SD:([\d.]+),([^|>\s]+)")
        pos_pattern = re.compile(r"\|[WM]Pos:([\d.-]+),([\d.-]+)")
        current_file = ""
        was_running = False
        cpu_temp = "Н/Д"
        
        last_ping_time = 0
        last_esp420_time = 0

        start_time = None
        start_percent = 0.0

        while self.is_watching:
            cnc_ip, cnc_port = self.get_cnc_websocket_config()

            if not cnc_port:
                self.root.after(0, lambda: self.lbl_cnc_status.config(
                    text=f"Резка: Станок не отвечает по HTTP ({time.strftime('%H:%M:%S')})", fg="red"
                ))
                time.sleep(5)
                continue

            uri = f"ws://{cnc_ip}:{cnc_port}"
            self.root.after(0, lambda p=cnc_port: self.lbl_cnc_status.config(
                text=f"Резка: Порт {p} определен. Подключение...", fg="orange"
            ))

            ws = websocket.WebSocket()
            try:
                ws.connect(uri, subprotocols=["arduino"], skip_utf8_validation=True, timeout=1)
                self.root.after(0, lambda: self.lbl_cnc_status.config(
                    text="Резка: Подключено к сокету. Ожидание работы...", fg="green"
                ))
            except Exception:
                time.sleep(3)
                continue

            try:
                while self.is_watching:
                    current_time = time.time()

                    if current_time - last_ping_time >= 0.5:
                        self.send_heartbeat_cmd()
                        last_ping_time = current_time

                    if current_time - last_esp420_time >= 20:
                        fallback_temp = self.get_cpu_temperature_fallback()
                        if fallback_temp != "Н/Д":
                            cpu_temp = fallback_temp
                        last_esp420_time = current_time

                    try:
                        message = ws.recv()
                        if isinstance(message, bytes):
                            message = message.decode("utf-8", errors="ignore")

                        is_running = "<Run" in message
                        is_idle = "<Idle" in message
                        match = sd_pattern.search(message)
                        match_pos = pos_pattern.search(message)

                        if match_pos:
                            x_coord = float(match_pos.group(1))
                            y_coord = float(match_pos.group(2))
                            self.root.after(0, lambda x=x_coord, y=y_coord: self.draw_cnc_point(x, y))

                        if is_running and match:

                            if not was_running:
                                self.root.after(0, self.visualize_gcode_file)

                            was_running = True
                            percent = float(match.group(1))
                            filename = match.group(2)
                            current_file = filename[1:]

                            # Инициализируем таймер при старте резки нового файла
                            if start_time is None or percent < start_percent:
                                start_time = time.time()
                                start_percent = percent

                            # Расчет оставшегося времени (ETA)
                            eta_str = "Расчет..."
                            elapsed_time_str = "Расчет..."
                            if percent > start_percent:
                                elapsed_time = time.time() - start_time
                                percent_done = percent - start_percent
                                percent_left = 100.0 - percent
                                
                                # Сколько секунд осталось до конца
                                remaining_seconds = (elapsed_time / percent_done) * percent_left
                                
                                # Форматируем секунды в ЧЧ:ММ:СС или ММ:СС
                                if remaining_seconds > 0:
                                    mins, secs = divmod(int(remaining_seconds), 60)
                                    hours, mins = divmod(mins, 60)
                                    if hours > 0:
                                        eta_str = f"{hours}ч {mins}м {secs}с"
                                    else:
                                        eta_str = f"{mins}м {secs}с"
                                else:
                                    eta_str = "0с"

                                # Форматируем секунды в ЧЧ:ММ:СС или ММ:СС
                                if elapsed_time > 0:
                                    mins, secs = divmod(int(elapsed_time), 60)
                                    hours, mins = divmod(mins, 60)
                                    if hours > 0:
                                        elapsed_time_str = f"{hours}ч {mins}м {secs}с"
                                    else:
                                        elapsed_time_str = f"{mins}м {secs}с"
                                else:
                                    elapsed_time_str = "0с"

                            # Безопасное обновление интерфейса (Прогресс + Текст + Температура + ETA)
                            self.root.after(0, lambda p=percent, f=current_file, t=cpu_temp, eta=eta_str, elp=elapsed_time_str: [
                                self.cnc_progress.config(value=p),
                                self.lbl_cnc_status.config(
                                    text=f"Резка: {f} | {p:.2f}% | Прошло ~ {elp} | Осталось ~ {eta} | CPU: {t}", 
                                    fg="black"
                                )
                            ])

                        elif is_idle and was_running:
                            start_time = None  # Сбрасываем таймер для следующего файла
                            self.root.after(0, lambda f=current_file, t=cpu_temp, elp=elapsed_time_str: [
                                self.cnc_progress.config(value=0),
                                self.lbl_cnc_status.config(
                                    text=f"Резка: Обработка файла {f} завершена! Последняя темп. CPU: {t}, Время обработки: {elp}", 
                                    fg="green"
#                                ),self.clear_canvas()
                                )
                            ])

                            self.show_balloon("Резка завершена", f"Станок закончил обработку файла {current_file}")
                            self.send_message_to_telegram(f"Резка {current_file} завершена за {elapsed_time_str}")
                            if current_file != "cut.gc":
                                self.root.after(0, lambda f=current_file: [
                                    self.delete_file_command(f)
                                ])
                            current_file = ""
                            was_running = False

                    except (websocket.WebSocketTimeoutException, TimeoutError):
                        continue

            except (websocket.WebSocketConnectionClosedException, ConnectionResetError, OSError):
                self.root.after(0, lambda: self.lbl_cnc_status.config(text="Резка: Соединение потеряно. Переподключение...", fg="red"))
            finally:
                try:
                    ws.close()
                except Exception:
                    pass

            time.sleep(3)


if __name__ == "__main__":
    root = tk.Tk()
    app = AutoFileWatcherApp(root)
    if "--minimized" in sys.argv:
        root.withdraw()

    root.mainloop()
