import streamlit as st
import pyodbc
import pandas as pd
import os
import time
import io
from datetime import datetime, date

st.set_page_config(
    page_title="Extraction Emissions — NSIA Vie",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded",
)

LOGO_NSIA  = "/9j/4AAQSkZJRgABAQAAAQABAAD/2wCEAAkGBwgHBgkIBwgKCgkLDRYPDQwMDRsUFRAWIB0iIiAdHx8kKDQsJCYxJx8fLT0tMTU3Ojo6Iys/RD84QzQ5OjcBCgoKDQwNGg8PGjclHyU3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3Nzc3N//AABEIAJQBCgMBEQACEQEDEQH/xAAcAAEAAQUBAQAAAAAAAAAAAAAABgEDBAUHAgj/xABEEAABAwMCAwQGBgULBQAAAAABAAIDBAURBiESMUETUWFxFCKBkaGxBxUjMlLBNnJ00eEWNUJigpKistLw8TREVYOT/8QAGwEBAAIDAQEAAAAAAAAAAAAAAAQFAQIDBgf/xAA4EQACAQMCAwQHBgcBAQAAAAAAAQIDBBESIQUxQRMiUXEGFDJhgaHRIzM0kcHwFVJTcrHh8UJi/9oADAMBAAIRAxEAPwDl6uCGEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEBsaW2fWOBbJWvnH3qSUhkh/UPJ3wPgolS67DessLxW6+PVfM6xpqfsvcwqiCWllMVRE+KQHdr24Kk05xqLMHlHNxcXiSwW+S2MBAVY1z3hjQS49BuVhtLmC/NRT08YfUNEeeQdsT7Fz7VN4ib6HzZjros9TQLICAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCABAVBIILSQQcgg7grGECV2jUlNWxst2poGVELtmVTxuzu4j0HiP4qkuuG1KWatm3F9V9PoTaVxGXcrGXddBPdmWxTdqDu2nlO5/Vd19vvXG045ql2dxHD8V+qN6tjhaoMydP8A0V3atLZry76vh59i31pXfk34+SuZXUcd3ciRpPqbHUz7DomA0dBTRT3J42jJyWD8UjufkOq5whOs8y5GzagtjmlZUzVk7p6mTje7ryx7OilxiorCOLbfMsrYwEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAOhxzQEk0foq66smxRgQUQOJKyUHhHfwj+kfDl4hcqlWNNbm8YOR9AaZ03Q6dtsVHSvkmLG4M8zuJ5/cPAKqlCEpuppWWSsvGM7Fi/XlsAdS0RHacnyD+h5eKqb3iSpvs6fMk0bdy3lyOG6o0nWUUs1fTvlrIHuL3l2XSsz+L8Q8f8AlWfDuNUrjFKp3ZfJka4s5Q70d0RMHOCOR5K9zkhFfzQEtsGlKK52uKrnqKtj35y2NzAOfi0rzXEuN17W4dKMVhfvxLO2soVKanJmTV6Ei7Mmhrpe0HJtQGuB9rQMee64UfSWer7aCx7uf+zpU4bHHce5DqmCWkqHwVDCyVhw5p/3uvUUqsKsFODymVU4uMsMv2ejjuF0pqOV72Mldhzozhw2J6ghcb2vK3t51Y80jejBTqKD6kpuWjaGkt9TUx1VYXQxOkDXlmDgZwcN8F5219IK9atCm4LDeOvj5llVsKcIOSb+RHbDZpb1VPjjeIoomh0khGcZ5ADqdirziPEIWNNSay3yX1IFvbuvLCJXHoa3NA7SqrHO6+swD3cOfivOS9JLlvuwivzf6osVw2n1bB0Lbif+qrQPB7P9KwvSW66wj8/qZ/h1LxZ5doS3kerW1oPiWEf5VsvSW55uEfn9Q+G0+jI1qGwzWSaMOlE0EuezkDeHcdCM7Feg4bxKF8nhYa5/Urrm2dB4zlM3lr0dQ11tpquSrrGvmia9zWlgAJHT1VTXfH69C4nTjBYTxvn6k2jY0501JvmRq90Mdtuk9JE9z2R4DXPxk7Z3wr+wuJXNvGtJYbK+4pqnUcUYKmHEmVo0XDVW+KevqKmOeQcXBFwgNB5ZyDvheXvPSCdKtKFGKcV45/QtKHD4ygpSbyyxqHSUVstzquimqJuzI7Vspbs3vGAOS68N45K5rdjWSWVtjPPw5mtzYxp09UGRTfu/ivRlaEAQBAEAQBAEAQBAEAJONjv3d6Al2idHsvcray7OdFbQ77jTh0/gD0b3nn3d6j1a+jaPM6Qhnc7TS3KlpKaOnpGMhgjaGsjYAA0dwUBvO7JGMEL+kX6QZaCnda7PKW1ko+1mad4Gno3+se/p7lJoUdXelyOU542RptAX19xhNtq38dVC3Mbyd5GfvBx715X0g4Y6EvWKK7sufuf+yysbjWtEuaJj2D15hOaLDYhWstGdtHJcbVH9s31poG8njvb3H5+a9XwbjcoYt7l93o/D3P3FbeWiffgc5HTn7V7TqVHU6bo39HqTyPzXgOOfjpl/Y7W8WZn1pALu62vPBMWB7CTjjB5+0KN6lU9WVwvZzh+469tHtXSZr9VafbdoWz0+G1kQwOgePwn8lN4TxR2k9FT2Hz93v+pwu7Xto5j7SIbppj49SUUcjS17ZsOa4bg4K9TxWUZWFSSezRWWqxcRT8ToN+/mK4fs0n+UrxHDvxdL+5Fzcfcz8mR/6OntNLWxDHaiVrz+rw4HxBV36TRfaU5Plh/5IfDWtMkb69QXOeCNtpq2Uz2u9cvbniHn09yp7GpaU5y9ZhqXQmVo1ZJdlLBpXW7Vo3bc4XeRA/JWquuC/wBF/v4kXsrz+YxpqfWUbS4VHGB+B7Sfku8KvA5PeOPPJzlG+iuZG7rXXOpeKe6TSl0bs8EjcYOMZ+KvrS2tKX2lusZ6ogValWW1U6Ppw5sFu/ZmfJeE4n+Mq+bL62+5j5EB1d+kVX5j5L2nBvwNP4lLe/fy+BXSls+tLswPb9hDiSX37D2n5Fa8XvHa22Y+1LZfv3Czo9rUWeS5nQrrcIbXQS1Uw4gwYDW83Ho0LxVnazuq6pRfPqXdWqqUNTLsEsFwoWyx+vDUR+8Fc6kKltWcXtJMzFqpDPRnLb1b3Wu5zUh+605Ye9p5fn7l9DsbpXVvGqvj5rmeer0uyqOP5GCpZyCAIAgCAIAgCAIAgMm3UvptbDTEkNe71iOjRuVpUnojk2isvB0aKr7GJkcJ4I2ANa0cgAqttt5ZKSwUnupp4JZnyHEbC4+QGfySMctIPZHNJ5pamZ89Q4ulkdxPPiVbJJLCIbeTMsFc623ygrWOIEU7ePxYThw/ukqPeUFXoTpy6r5nSjNwqKSPoc0jcr532KL3WwaUeHtWexQ1nGPpMsUdnv4mpm8MFa3tQ0cmvz637/avbcGuZVrfTPnHb4dCouqahUyupvtG/o/Se35leW43+On++ha2P3ESK64e6PUTXsJa5sTHBzTgg7r0PAIqVjpksptlfxBtV8rwRJ9LX5t2puync1tZGPXH4x+IfmqHi3DHaT1w9h/In2l12yw+aL9bZI5r1R3SEiOaF/2u20jcY94z7lxocSnC1nbT3TW3uNp20XVVSPQv37+Yrh+yyf5SuHD/AMZS/uRvcfcz8mcytlRW0lT6Vbu2ErRwksYXAjuPRfQLmlb1odnWxjzwUNKdSD1UySQaxu0bAJ7T2jvxMZJHn3g/NUNTgFpJ5hVx5tP6E+N9WS70cmSzWk4x2tmnHi1xPzauD9Hqedq6+X1NlxCXWmbyx3f63ZK/0KopgwgfbN2dnPL3fJVF/YeptLWpZ8CZQr9rl6WjRfSJTsMVFVgfa9o6InvaRn4EfFXPozVl2lSlnbCfk/8AhD4jBYjLBv8ATv8AMNu/ZmfJUfEvxlTzZOtvuY+RAdXfpDWeY+QXtODfgYfvqUt79/L4E20pavqu0sbIB2832kx8eg8gF5Ti94ru5yvZWy/V/EtrSj2VPD5syrvaKa7tiZVmXgjJIbG/h37z/vqo9nf1bNt0sZfib17eFZJTLlqtsNqpfRaV0piDi4B7+LGefRaXd3O7q9pUxn3I2pUo0oaYmk1zavS6BtZE37elG/8AWjPP3Hf3q14BeujW7GXsy/yRL+jrhrjzRz4b/v717XDKVjrjqgCAIAgCAIAgCAIDMs83Y3CN2cZBaPMrjcJum8HSm8SJL6U7J5qtJJaq5XzUk8YBPHG5vvBW1NpTT95iS7pEs7DKtiGXIGOfPExo9Zz2tHiSdlrNqMHJ9EzMfaR9E+lgYHdsvl3rGT0nZg1gG+UVfcaDmn0u1rJ6u3QBwMkbHPdjoCdvkvW+jalonOXLKKu/aTiizpm/Wyis9PT1VU1krM8TSDtuovFOGXVe7lOnHKZ3tLmlClGMnuR3V9bT113M9LIHxiJrc+Ku+DW1W3tdFVYeWQrypCpV1QeUaqmnlpZ46ineY5ozljhz/wCFY1aUK0HTqLKZHjNwaaJ9btZW+eJorQ6nm24vVJaT3grxtz6P3MJfY96PzLilfwku/wAz3d9Q2motNbBDWMfJJA9rWgHckYCxZcJvKdzCcobJpivdUZUpJS5oi+k75HZ6iVlU1xpp8ZLdyxw646/wCvuMcNleQjKD70c/FeBAs7lUH3uTJk3VFmcAfTGjP4gQvLy4LfJ7QLRXtB/+h/KizH/vWY67FFwa+/kHrlv/ADFHaoszRn0xpHM8LSVmPBb57dmPXKK/9EQ1XfGXmeFlK14p4eI5cMFxON16fg/DJWUW6j7zx8MdCru7lVpLHJEksmoLVTWeigmq2tkjhaxwIOxAVDfcKvKtzUnCGzbLChdUo0opvfBoJai21ern1lRUNFG0h/ER98gDA/33K6hRu6XDFRpx7/LyyQpTpTudUn3SQXXVlDFb5nW+obLU4xG0DkT1PlzVJacEryrxVeOI9dyZWvqSg9D36ER/lLfP/IyD/wBUf+lel/g/D/6S/OX1K712v/MBqa+A5Nxccb4MUeD/AIVn+D2H9Nfm/qPXa/iTOn1VaJ6WM1FSyN7mfaROB9UnmCvK1eCXsKj0Rylyf+C0jeUZRzNkUpqChqp7rSUfDMQztaKQc/V3LfcfgvR1bivThRq1dlnE159SthTpzc4x36oyJrVTiOakhhiNRTU0XaSnOTM8+fcQuUL2rqVapJ6ZSlhbeylsdJUIYcEt0lv72Yd5sP1XTmUTiThk7N4LcYPeN9xnIUqy4l6zNRccZWf+nGvbOlHOeRpVaEUIAgCAIAgCAZI5bePcgJ9pnsL5CWhwbVRj7VnePxDwVZWpaHtyJMJqRu/5PHq1cjcgOq7JLZbhu3EFQS6M+PUeasqFRTjgjTjhl/QtqNwvMdTID6PRntHE8i/m0e/1vYO9VPH7z1e1dNe1Pb4dSVY0e0qqXRHU8nvXznSy+MG83Wns9E+qqnnbZjB957u4BTLKxrXlZUqf/DlWrRpR1M5Dc66e5V81ZVOzJIdwDs0dAPAL6fbW0LSkqMOSPO1KjqScmbXRtjpr1XVBuNQ6ltlHB2tTOzmCTwsaM9S4/wCErarUcFtzMQjnc8nTdS3WP8m3SNjmNWKcSEbcJOzv7vzwtu0WjWNPewbX6p0hUXWaxwV9zpK6Nz4xV1fAIHPbnZzebQccyueqoo6nubOEVsYdqstsp9PyX/UUtUacVZo44KLhJc8DJJc7YDbbvWZTblojj4mFBYyz3PZbNVVNlls9wlfR3Ko7CSCct7emIIG+OhB2Ka5JNSW6GlZ2Zq7xbo6HUtVa45HuiiqxCHO5kZAz8VvGTcFI1a72CSHSdopLvqmGtnrjRWSKN7exLe0fxHfnsuTqScYtc2bqK6mLT2bTt7pLi2w1Nyir6KldViOsYwtkY0gOGW8juFlznCSUuoxFrYsaH01TagfVS3GqfS0cPZxMkaB608rsMbk9MZJHiFmrU0YwtzWMFLdlnSunW3PVwsd3lkpwwzNmczYtLGk9em3uWalXTDVEKOZYLkWljBrik09WvcIp6hrWzM244nAlr2+Y/NO1+z1oaO9gW7T9CKe5XW9Vc0Fro6w0cTYWgy1MuSeFudhsMk/uKxKo3hLdmdPiWrrQWGoslTc7BVVMM1IWiahuBYHva7OHMI2djByOmFtGc4y0y5e4zhPkbe9WfRthr/QLhUXh1QIY5HdkI+H12h22fNaQlVmsxMSUI8zXWey2m8XS5SU9VWsstBS+kvc5jTO8DAIAG3MlZnOcEs82Ixi2eaqi05X2eqrrBWVVPPSFvFSV7mEzNJxmMt5kdyytaks4eeqMNLoaGiqpqGrjqqZ3DNGdnY594SvRhcU3TqcmKdSUJKS5ov8A1pV9pVyCQCSqIMruHfIOdu7dcfUqOmEcbQ5fljc27afefV8ytddauuj4J+xAL+0eY4g0yPxjicepS3sqVvLVDPgsvOF4IzVryqLDMFSziEAQBAEAQBAVBwUBdo6mooKmOropnQTwniZI07t9nUd45Ec0aTWGjKZ23QuvbRfRFQ3ZsVDcyQwdIpndOEnkT3H4qvq0JQ3XI7wnnmSLWun7Tc7BUU1eOzcRxQSNHrskHIj5EdQok7qNtHtGdY03UeCI2e2wWmgjpKduw+8483u6kry95Wd1VdWp+0WdGCpR0xMHUOpaOysdG4iaqx6sDTv/AGj0C72XB53TzjEfE0r3UaS8Tmd2ulXd6o1FbJxO5MaNmsb3NHReztbSlaw0Ulj/AC/Mp6tWVWWqRhHpk7Dv6KSlucieU5tFh0NS0l7p62WS+S+lvZSSNjcImECMEnpnfHeoz1Tq5i+R2WIx3Mm9wW7U02nL9S1U9sp6iX6vnqJXDjglYCYi4jqcc/asQk4KUXuHiTyjY0UGrK+6MtmtLBTXG2sJE9xqYGMdFGOcjZm46b961bpxjqg8PwMrPJml09Be6G2VVfoetfXR+mSRVVuEbZB2YJEUhYfvcTRzGDy54K3k4t/aLBjG2Il+8sioY9O3m8Wels16NyHaw0zBGJacbmR0Y+6Q7A791iGWpQi8rA8y1fdH36t11PUUdulmo6msbPFVswYjHkHi4s4AWY1YKljO4cW5ZNkLvEbt9I1zoo6ashbBEWCeMSwyYcRuDsRsfctXDMIRZsnzMChuUmp9JXS3WilobXdYmdtPT22lZC24U4+83YZ4h3ZwfIraUezmnJtownqWxWqksuntN2ayXqjuEtW5wukvocjI+zldkM4s9Q3YLCUpzco7LkMqKwzc0kdPX66s+prbG4Ul3oKlzs4JZMyJzXh2Ns8vM57lzbapuD6BLfJq/ovqqfUFRZKC4SBtzs0jZqCYneWD+nCf1di3w9ud660Z08mINN+Rhinn1Jpi42a3RtluVtvUtWKZjgHTwv4mktzzIOdu7zWyxTmpPk0H3k0aOr0pVW7TVddL92tudtHRU8reGSpefveqdwAOv8F1VXM1GO5ooNLLOgatOrvrcfUunaSuo/RoeGeS3xyuJ4BkcRIJ3UamqWnMmdHki9lt+oX6guUsEjrRqSKET09FFGyMVAP3mhpy3GMHHtXWUoKC2yjRassz7lDX3HTN4rNZafpaCopoR6HcBTinmlnztGQPvg7+HzWsdKmlB5Nua3Oc5JUo4BAEAQBAEAQBAEAQBAPDvQGzsViqb7OY4RiBpxLM5uWtHcO8+H8FDvb2nawevn0R3o0ZVXhbHTay60dhoKeC4XCR/YR8MbZpDJI4e1eUVO64jV1xX0Raa6VCOG9ysN4sd7s8sNLdJqeskZ6hADXxH9U8x5KzocLVvLXV3fyI07rtFiLwcpuduqbbVOiqcP4nEtmByJO85PXzXoYTjJd0r5RaeWYi3NQgKue9+ON73YGBxOJwO5FtyGSoe4RujDjwOOS3JwT347065GT06ed1OKZ1ROaccoTK4sHdhucLCSXIzqZ5ikkhlEsMj4pRykjeWuHtG6Nava3CbXISvfNI6WZ75JHfefI4uc7zJ5rPLkYbyemzzsp3UzZ5hTu5wiRwjP8AZzj4LDSlzM6meA5wDgHOAcMOwSMjuPesmAxzmPD43uY8Zw5pwRnnghYwgHOc93HI9z3/AInuLj7ys+QPTZZWtDWyyNaCSGh5ABPNOuQeWucwtLHFrm8i04I8iEADnNkEjXObI05D2khwPfnnlMBPBWaWWeXtaiWWaTGOOV5e7Hdk74WEktkZbbLgq6ocqup/+79vimF4DLLUjnyydpK975Mg8b3EuGOW53WUschlnuonnqXNdVTzVDmDDTNI55aO4ZJwsJJcg22W1kwEAQBAEAQBAEAQBANs7nCA21Fb6GDhmvlT2Q5iki3lf5/gB8cFQq1erPu28c//AF0X1O0IQW9R7GdW6vqPR20dohZb6Rg4W8Ay/Hn0PxUajwiGrta71v5HWd1LTpprCI44udI573Oe9xy57iS4nxJ3VqkksIiPcoNiC3Yg5BGxBWQZwuk74TDUETxnbDufvUeVCOdUNjp2niYb+DiPDkDoCt4zkniSMOK5xPK6mgQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAEAQBAASORQAADkMeSe8BAOSAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAIAgCAID/9k="
LOGO_SMALL = "iVBORw0KGgoAAAANSUhEUgAAACAAAAAgCAMAAABEpIrGAAAAyVBMVEVHcEzarznXrDLYvHfk39Hn6One3+D+/v719fXOwKLm5ub28OHTqjj7+/vesDHfryrarjPz8/Py8OzksCPdri+1pIPe3+DguUza293Gx8noty+wsrWGh4nmtzHqvDmfoKOXmZyWmJvuxUpnZ2mHiYx8fYDz0WTxzVntxEp6e3301Gd2d3loaWv32nNsbW9sbXD323b43Xj33HZmZ2llZmjy0WJdXmBXV1lVVVfuxk1NTU/rvj6jpai+v8L8/f7Tqz7+/f3WtFb9/v8MhJOCAAAAQ3RSTlMAvP/9//9H//8Xbf/+3Eb/gJ3h/94J2yv//v//MWT/3f+f/4j//4X/o7z//1b/2f/S/87//8D/2//g/////+7/lf+hlWu3XQAAATRJREFUeAFt0tWCwyAQBdDbOLvUS6i7t+vu8v8fFRkmrOQk6MgT+KHiOK7nZwKUq3hhlBEodxLmTmUFZUTVxB1HylppOcXrTqYBZjQj0mrXSUfhp9gnMRp1plEQcZfEACptViviPaaQ6hdMhhqwITKjcUEjM5kaM5C5hdRiuVzRp0DWm9R8k9kCasV2MPR+v9lnI50FFgd2BDuz1ji/YEOwy6vCNW5StzkBdre3cF8Y2oSNhYdHdgR7mqc2+XjC4pktwF6sLdQje4Ah+pYGFrdsCDJqt+ttGhWkDmwH0mkXkBFLRi1q7RT10Mio4asxoQZ1VoMRvBknABo/40x3DQHtSIdo/KDMm38XH0ZFgZFPyvgy8Qb+CfK4zMMdjTLfUR6XVF5CSJmGHVehXO0jJV2vGytYCSulSTqlBkJNAAAAAElFTkSuQmCC"

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, sans-serif;
    font-size: 15px;
    -webkit-font-smoothing: antialiased;
}
#MainMenu, footer, header { visibility: hidden; }
.block-container {
    padding-top: 0 !important;
    padding-bottom: 2rem !important;
    max-width: 100% !important;
}

/* ═══ TOPBAR ═══ */
.topbar {
    background: #0A1E46;
    padding: 18px 30px;
    margin-bottom: 1.5rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-left: -1rem;
    margin-right: -1rem;
}
.topbar-brand { display: flex; align-items: center; gap: 16px; }
.topbar-logo  { height: 44px; width: auto; border-radius: 5px; display: block; }
.topbar-divider { width: 1px; height: 38px; background: rgba(255,255,255,.2); flex-shrink: 0; }
.topbar-name  { color: #fff; font-size: 19px; font-weight: 700; margin: 0; letter-spacing: -.2px; line-height: 1.2; }
.topbar-name span { color: #E8A015; }
.topbar-sub   { color: rgba(255,255,255,.45); font-size: 12.5px; margin: 3px 0 0; letter-spacing: .02em; }
.topbar-right { display: flex; flex-direction: column; align-items: flex-end; gap: 5px; }
.pill {
    padding: 5px 14px; border-radius: 20px; font-size: 12px; font-weight: 500;
    border: 1px solid rgba(255,255,255,.2); background: rgba(255,255,255,.08);
    color: rgba(255,255,255,.7); font-family: 'JetBrains Mono', monospace;
}
.pill-ok  { background: rgba(22,163,74,.18); border-color: rgba(74,222,128,.3); color: #86efac; font-family: 'Inter', sans-serif; }
.pill-db  { background: rgba(232,160,21,.12); border-color: rgba(232,160,21,.3); color: #fbbf24; font-family: 'JetBrains Mono', monospace; font-size: 11.5px; }

/* ═══ SIDEBAR — fond blanc cassé comme la capture ═══ */
[data-testid="stSidebar"] {
    background: #11265B !important;
    border-right: none !important;
}
[data-testid="stSidebar"] .block-container { padding-top: 0 !important; }

/* Tous les textes sidebar en blanc/clair */
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] .stTextInput label,
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stNumberInput label,
[data-testid="stSidebar"] .stRadio label,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] div {
    color: #CBD5E1 !important;
}
[data-testid="stSidebar"] label {
    font-size: 12.5px !important;
    font-weight: 500 !important;
    color: #94A3B8 !important;
    text-transform: uppercase !important;
    letter-spacing: .07em !important;
}
[data-testid="stSidebar"] .stRadio label {
    font-size: 14px !important;
    font-weight: 500 !important;
    color: #E2E8F0 !important;
    text-transform: none !important;
    letter-spacing: 0 !important;
}

/* Inputs sidebar — fond légèrement plus clair que le bg */
[data-testid="stSidebar"] input,
[data-testid="stSidebar"] textarea {
    background: #1B3570 !important;
    border: 1px solid #2E4D8A !important;
    border-radius: 7px !important;
    color: #E8EFF8 !important;
    font-size: 13.5px !important;
    caret-color: #E8A015 !important;
}
[data-testid="stSidebar"] input::placeholder {
    color: #5A7A9A !important;
    opacity: 1 !important;
}
[data-testid="stSidebar"] input:focus,
[data-testid="stSidebar"] textarea:focus {
    border-color: #E8A015 !important;
    box-shadow: 0 0 0 2px rgba(232,160,21,.2) !important;
    background: #1E3D7A !important;
}

/* Selectbox sidebar */
[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background: #1B3570 !important;
    border: 1px solid #2E4D8A !important;
    border-radius: 7px !important;
    color: #E8EFF8 !important;
}
[data-testid="stSidebar"] [data-baseweb="select"] svg { fill: #94A3B8 !important; }

/* Number input sidebar */
[data-testid="stSidebar"] [data-testid="stNumberInput"] input {
    text-align: center !important;
    font-weight: 600 !important;
    color: #E8EFF8 !important;
    background: #1B3570 !important;
    border-color: #2E4D8A !important;
}
[data-testid="stSidebar"] [data-testid="stNumberInput"] button {
    background: #1B3570 !important;
    border: 1px solid #2E4D8A !important;
    color: #94B8D8 !important;
    border-radius: 6px !important;
}
[data-testid="stSidebar"] [data-testid="stNumberInput"] button:hover {
    background: #1E3D7A !important;
    border-color: #E8A015 !important;
    color: #E8A015 !important;
}

/* Radio sidebar — style pill sélectionné gold */
[data-testid="stSidebar"] .stRadio [data-testid="stWidgetLabel"] {
    display: none;
}
[data-testid="stSidebar"] .stRadio > div {
    gap: 6px !important;
    flex-direction: column !important;
}
[data-testid="stSidebar"] .stRadio label {
    background: #1B3570 !important;
    border: 1px solid #2E4D8A !important;
    border-radius: 8px !important;
    padding: 8px 14px !important;
    display: flex !important;
    align-items: center !important;
    cursor: pointer !important;
    transition: all .15s !important;
    width: 100% !important;
}
[data-testid="stSidebar"] .stRadio label:hover {
    background: rgba(232,160,21,.15) !important;
    border-color: rgba(232,160,21,.4) !important;
}
[data-testid="stSidebar"] .stRadio input[type=radio]:checked + div {
    color: #E8A015 !important;
}

.sb-header {
    background: #0A1E46;
    padding: 18px 16px 18px;
    margin: 0 0 0 0;
    display: flex;
    align-items: center;
    gap: 12px;
    border-bottom: 2px solid rgba(232,160,21,.4);
}
.sb-header img { height: 40px; width: auto; }
.sb-header-title { color: #E8A015; font-size: 13.5px; font-weight: 700; letter-spacing: .01em; }
.sb-header-sub   { color: rgba(255,255,255,.5); font-size: 11.5px; margin-top: 2px; line-height: 1.3; }

.sb-section {
    font-size: 10px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: .12em;
    color: #6A90B8;
    margin: 18px 0 8px;
    padding-bottom: 6px;
    border-bottom: 1px solid #1D3668;
}

/* Bouton sidebar */
[data-testid="stSidebar"] .stButton > button {
    background: rgba(232,160,21,.15) !important;
    border: 1px solid rgba(232,160,21,.4) !important;
    color: #E8A015 !important;
    font-size: 13.5px !important;
    font-weight: 600 !important;
    border-radius: 8px !important;
    height: 40px !important;
    width: 100% !important;
    letter-spacing: .01em !important;
    transition: all .15s !important;
}
[data-testid="stSidebar"] .stButton > button:hover {
    background: rgba(232,160,21,.28) !important;
    border-color: #E8A015 !important;
    box-shadow: 0 3px 12px rgba(232,160,21,.2) !important;
}

.conn-status {
    font-size: 13px; font-weight: 600;
    padding: 8px 12px; border-radius: 7px; margin-top: 6px;
}
.conn-ok  { background: rgba(22,163,74,.2); border: 1px solid rgba(74,222,128,.3); color: #86efac; }
.conn-err { background: rgba(244,63,94,.15); border: 1px solid rgba(244,63,94,.3); color: #fda4af; }
.conn-pending { background: #1B3570; border: 1px solid #2E4D8A; color: #6A90B8; }

.sb-footer {
    font-size: 11.5px; color: #4A6A8A; text-align: center;
    padding: 12px 0 4px; border-top: 1px solid rgba(255,255,255,.06);
    margin-top: 16px; letter-spacing: .02em;
}

/* ═══ MAIN AREA BUTTONS ═══ */
.stButton > button {
    font-family: 'Inter', sans-serif !important;
    font-size: 14px !important; font-weight: 600 !important;
    border-radius: 8px !important; height: 42px !important;
    transition: all .15s ease !important;
}
.stButton > button[kind="primary"] {
    background: #0B3D6E !important; color: #fff !important; border: none !important;
    box-shadow: 0 1px 4px rgba(11,61,110,.25) !important;
}
.stButton > button[kind="primary"]:hover {
    background: #0e509a !important;
    box-shadow: 0 4px 16px rgba(11,61,110,.3) !important;
    transform: translateY(-1px) !important;
}
.stButton > button:not([kind="primary"]) {
    background: #fff !important; color: #374151 !important;
    border: 1px solid #CDD5E0 !important;
}
.stButton > button:not([kind="primary"]):hover {
    background: #F4F6FA !important; border-color: #94A3B8 !important;
}
.stDownloadButton > button {
    font-family: 'Inter', sans-serif !important; font-size: 14px !important;
    font-weight: 600 !important; background: #16A34A !important;
    color: #fff !important; border: none !important; border-radius: 8px !important;
    height: 42px !important; box-shadow: 0 1px 4px rgba(22,163,74,.25) !important;
}
.stDownloadButton > button:hover {
    background: #15803d !important;
    box-shadow: 0 4px 14px rgba(22,163,74,.3) !important;
    transform: translateY(-1px) !important;
}

/* ═══ KPI CARDS ═══ */
.kpi {
    background: #fff; border: 1px solid #E2E8F2; border-radius: 12px;
    padding: 18px 20px 16px; position: relative; overflow: hidden;
    transition: box-shadow .2s;
}
.kpi:hover { box-shadow: 0 4px 18px rgba(0,0,0,.08); }
.kpi::before {
    content: ''; position: absolute; left: 0; top: 0; bottom: 0;
    width: 4px; border-radius: 12px 0 0 12px;
}
.kpi.navy::before  { background: #11265B; }
.kpi.gold::before  { background: #E8A015; }
.kpi.green::before { background: #16A34A; }
.kpi.indigo::before{ background: #4F46E5; }
.kpi-label { font-size: 10.5px; font-weight: 700; text-transform: uppercase; letter-spacing: .1em; color: #94A3B8; margin-bottom: 8px; }
.kpi-val   { font-size: 20px; font-weight: 700; color: #0F172A; line-height: 1.1; letter-spacing: -.3px; }
.kpi-sub   { font-size: 12.5px; color: #64748B; margin-top: 5px; }

/* ═══ TABS ═══ */
.stTabs [data-baseweb="tab-list"] {
    gap: 0; border-bottom: 2px solid #E2E8F2; background: transparent;
}
.stTabs [data-baseweb="tab"] {
    font-family: 'Inter', sans-serif; font-size: 14.5px; font-weight: 500;
    color: #64748B; padding: 12px 22px; border-bottom: 2px solid transparent;
    margin-bottom: -2px; background: transparent; letter-spacing: .01em;
}
.stTabs [aria-selected="true"] {
    color: #11265B !important; border-bottom-color: #E8A015 !important; font-weight: 700 !important;
}
.stTabs [data-baseweb="tab"]:hover:not([aria-selected="true"]) {
    color: #11265B !important; background: rgba(17,38,91,.05) !important;
    border-radius: 6px 6px 0 0;
}

/* ═══ SECTION HEADER ═══ */
.sec-head { display: flex; align-items: center; gap: 10px; margin: 12px 0 16px; padding-bottom: 11px; border-bottom: 1px solid #EEF2F8; }
.sec-bar  { width: 4px; height: 20px; background: #E8A015; border-radius: 2px; flex-shrink: 0; }
.sec-title{ font-size: 16px; font-weight: 700; color: #0F172A; letter-spacing: -.2px; }

/* ═══ ALERTS ═══ */
.alert { border-radius: 9px; padding: 12px 16px; font-size: 14px; line-height: 1.55; margin-bottom: 1rem; display: flex; align-items: flex-start; gap: 12px; }
.alert svg { flex-shrink: 0; margin-top: 1px; }
.alert-info    { background: #EFF6FF; border: 1px solid #BFDBFE; color: #1E3A8A; }
.alert-success { background: #F0FDF4; border: 1px solid #BBF7D0; color: #14532D; }
.alert-error   { background: #FFF1F2; border: 1px solid #FECDD3; color: #881337; }
.alert-warn    { background: #FFFBEB; border: 1px solid #FDE68A; color: #78350F; }

/* ═══ RESULT BANNER ═══ */
.result-banner { background: #F0FDF4; border: 1.5px solid #86EFAC; border-radius: 10px; padding: 14px 18px; display: flex; align-items: center; justify-content: space-between; margin-bottom: 1rem; gap: 16px; }
.result-banner-left { display: flex; align-items: center; gap: 12px; }
.result-banner-icon { width: 36px; height: 36px; background: #22C55E; border-radius: 50%; display: flex; align-items: center; justify-content: center; flex-shrink: 0; color: #fff; font-size: 17px; font-weight: 700; }
.result-banner-title { font-size: 15px; font-weight: 700; color: #14532D; }
.result-banner-sub   { font-size: 13px; color: #166534; margin-top: 2px; }

/* ═══ PATH BADGE ═══ */
.path-label { font-size: 10.5px; font-weight: 700; text-transform: uppercase; letter-spacing: .09em; color: #94A3B8; margin-bottom: 5px; }
.path-badge { background: #F1F5F9; border: 1px solid #DDE3EE; border-radius: 8px; padding: 10px 14px; font-family: 'JetBrains Mono', monospace; font-size: 12.5px; color: #334155; display: flex; align-items: center; gap: 8px; }
.path-badge-dot { width: 8px; height: 8px; border-radius: 50%; background: #E8A015; flex-shrink: 0; }

/* ═══ TABLE ═══ */
.table-title { font-size: 16px; font-weight: 700; color: #0F172A; }
.table-sub   { font-size: 13px; color: #64748B; margin-top: 2px; }

/* ═══ PROGRESS ═══ */
.stProgress > div > div {
    background: linear-gradient(90deg, #11265B 0%, #1a4fa3 55%, #E8A015 100%) !important;
    border-radius: 4px !important;
}

/* ═══ METRICS ═══ */
[data-testid="metric-container"] {
    background: #fff; border: 1px solid #E2E8F2; border-radius: 10px; padding: 16px 20px !important;
}
[data-testid="metric-container"] label {
    font-size: 11px !important; font-weight: 700 !important; text-transform: uppercase !important;
    letter-spacing: .08em !important; color: #9CA3AF !important;
}
[data-testid="metric-container"] [data-testid="stMetricValue"] {
    font-size: 26px !important; font-weight: 700 !important; color: #0F172A !important;
}

/* ═══ DATAFRAME ═══ */
[data-testid="stDataFrame"] { border-radius: 10px !important; overflow: hidden !important; border: 1px solid #E2E8F2 !important; }

/* ═══ CODE ═══ */
.stCode, [data-testid="stCode"] pre { font-family: 'JetBrains Mono', monospace !important; font-size: 12.5px !important; border-radius: 9px !important; line-height: 1.6 !important; }

/* ═══ EMPTY STATE ═══ */
.empty-state { text-align: center; padding: 48px 24px; background: #F8FAFD; border: 1.5px dashed #C8D3E8; border-radius: 12px; margin-top: 8px; }
.empty-state-logo  { height: 56px; width: auto; opacity: .55; margin-bottom: 14px; }
.empty-state-title { font-size: 17px; font-weight: 600; color: #374151; margin-bottom: 8px; }
.empty-state-sub   { font-size: 14px; color: #6B7280; line-height: 1.6; }
.empty-state-sub a { color: #11265B; font-weight: 600; text-decoration: none; }

hr { border-color: #EEF2F8 !important; margin: 1.25rem 0 !important; }
[data-testid="stExpander"] { border: 1px solid #E2E8F2 !important; border-radius: 9px !important; }
</style>
"""

# ════════════════════════════════════════════════════════════════
# SQL BUILDER
# ════════════════════════════════════════════════════════════════
def build_sql(date_debut: str, date_fin: str, env: str, lot: str, filtre_date: str = "DATE COMPTABLE CALCULEE") -> str:
    where_env = ""
    if env == "INDIVIDUEL":
        where_env = "\n  AND QB.[SOURCE] = 'INDIVIDUEL'"
    elif env == "GROUPE":
        where_env = "\n  AND QB.[SOURCE] = 'GROUPE'"

    where_lot = ""
    if lot == "Lot 1 — Payees (INENC=O)":
        where_lot = "\n  AND QB.[STATUT QUITTANCE] = 'O'"
    elif lot == "Lot 2 — En attente (INENC=N)":
        where_lot = "\n  AND QB.[STATUT QUITTANCE] = 'N'"
    elif lot == "Lot 3 — Annulees":
        where_lot = "\n  AND QB.[DATE ANNULATION] IS NOT NULL"

    return f"""WITH CA_DETAILS AS (
    SELECT G.WNUCO, G.WNUPO,
        SUM(CASE WHEN G.WIGAR NOT IN('-DRE','-COU','-RPB') THEN G.MPPUCD ELSE 0 END) PRIME_PURE,
        SUM(CASE WHEN G.WIGAR NOT IN('-DRE','-COU','-RPB') THEN G.FDOSCD ELSE 0 END) CHARGEMENT_GESTION,
        SUM(CASE WHEN G.WIGAR NOT IN('-DRE','-COU','-RPB') THEN G.CHCCD  ELSE 0 END) CHARGEMENT_ACQUISITION,
        SUM(CASE WHEN G.WIGAR NOT IN('-DRE','-COU','-RPB') THEN G.FRACD  ELSE 0 END) FRACTIONNEMENT,
        SUM(CASE WHEN G.WIGAR IN('-COU','-DRA') THEN G.MTTTCD ELSE 0 END) FRAIS_ACCESSOIRES,
        SUM(CASE WHEN G.WIGAR NOT IN('-RPB','-DRE') THEN G.MTTTCD ELSE 0 END) PRIME_COMMERCIALE,
        SUM(CASE WHEN G.WIGAR='-DRE' THEN G.MTTTCD ELSE 0 END) DROIT_ENTREE,
        'INDIVIDUEL' TYPE_ENVIRONNEMENT
    FROM NSIACIF.JAQUIGP G
    WHERE G.WNUPO > 0 AND LEFT(CAST(G.WNUPO AS VARCHAR(20)),1)<>'8'
    GROUP BY G.WNUCO, G.WNUPO
    UNION ALL
    SELECT G.WNUCO, G.WNUPO,
        SUM(CASE WHEN G.WIGAR NOT IN('-DRE','-COU','-RPB') THEN G.MPPUCD ELSE 0 END),
        SUM(CASE WHEN G.WIGAR NOT IN('-DRE','-COU','-RPB') THEN G.FDOSCD ELSE 0 END),
        SUM(CASE WHEN G.WIGAR NOT IN('-DRE','-COU','-RPB') THEN G.CHCCD  ELSE 0 END),
        SUM(CASE WHEN G.WIGAR NOT IN('-DRE','-COU','-RPB') THEN G.FRACD  ELSE 0 END),
        SUM(CASE WHEN G.WIGAR IN('-COU','-DRA') THEN G.MTTTCD ELSE 0 END),
        SUM(CASE WHEN G.WIGAR NOT IN('-RPB','-DRE') THEN G.MTTTCD ELSE 0 END),
        SUM(CASE WHEN G.WIGAR='-DRE' THEN G.MTTTCD ELSE 0 END), 'GROUPE'
    FROM NSIACIF.JPQUIGP G
    WHERE G.WNUPO > 0 AND LEFT(CAST(G.WNUPO AS VARCHAR(20)),1)<>'8'
    GROUP BY G.WNUCO, G.WNUPO
),
ENC AS (
    SELECT WNUCO ENC_WNUCO,'INDIVIDUEL' ENC_DOMAINE,
           MAX(DCRAT_) ENC_DCRAT,MAX(WNRGE) ENC_WNRGE,MAX(WNRGT) ENC_WNRGT,MAX(WNRGA) ENC_WNRGA
    FROM NSIACIF.JAENCAP WITH(NOLOCK) WHERE WNUCO>0 GROUP BY WNUCO
    UNION ALL
    SELECT WNUCO,'GROUPE',MAX(DCRAT_),MAX(WNRGE),MAX(WNRGT),MAX(WNRGA)
    FROM NSIACIF.JPENCAP WITH(NOLOCK) WHERE WNUCO>0 GROUP BY WNUCO
),
POLICES AS (
    SELECT NUMERO_POLICE,NUMERO_DE_AGENT_COMMERCIAL,[NUMERO DE CONVENTION],
           DATE_CREATION_POLICE,DATE_EFFET_POLICE,DATE_FIN_POLICE,DOMAINE
    FROM (
        SELECT
            JAPOLIP_WNUPO                                                            AS NUMERO_POLICE,
            JAPOLIP_JASCCDP_WINAG                                                    AS NUMERO_DE_AGENT_COMMERCIAL,
            CAST(NULL AS INT)                                                         AS [NUMERO DE CONVENTION],
            TRY_CONVERT(DATE,CAST(JAPOLIP_DCRPO AS VARCHAR(8)),112)                  AS DATE_CREATION_POLICE,
            TRY_CONVERT(DATE,CAST(JAPOLIP_DEFPO AS VARCHAR(8)),112)                  AS DATE_EFFET_POLICE,
            TRY_CONVERT(DATE,CAST(JAPOLIP_DFEPO AS VARCHAR(8)),112)                  AS DATE_FIN_POLICE,
            'INDIVIDUEL'                                                              AS DOMAINE,
            ROW_NUMBER()OVER(PARTITION BY JAPOLIP_WNUPO ORDER BY JAPOLIP_DCRPO DESC) AS RN
        FROM NSIACIF.JAPOLIP WITH(NOLOCK)
        UNION ALL
        SELECT
            JPPOLIP_WNUPO                                                            AS NUMERO_POLICE,
            JPPOLIP_JASCCDP_WINAG                                                    AS NUMERO_DE_AGENT_COMMERCIAL,
            JPPOLIP_WNPLAN                                                           AS [NUMERO DE CONVENTION],
            TRY_CONVERT(DATE,CAST(JPPOLIP_DCRPO AS VARCHAR(8)),112)                  AS DATE_CREATION_POLICE,
            TRY_CONVERT(DATE,CAST(JPPOLIP_DEFPO AS VARCHAR(8)),112)                  AS DATE_EFFET_POLICE,
            TRY_CONVERT(DATE,CAST(JPPOLIP_DFEPO AS VARCHAR(8)),112)                  AS DATE_FIN_POLICE,
            'GROUPE'                                                                  AS DOMAINE,
            ROW_NUMBER()OVER(PARTITION BY JPPOLIP_WNUPO ORDER BY JPPOLIP_DCRPO DESC) AS RN
        FROM NSIACIF.JPPOLIP WITH(NOLOCK)
    ) X WHERE RN = 1
),
QUITTANCES_BASE AS (
    SELECT
        WNUCO [NUMERO QUITTANCE],ANUCO [NUMERO POLICE EXTERNE],WNUPO [NUMERO POLICE],
        WNPRO [CODE PRODUIT],WUCLI [NUMERO CLIENT],WPAID [NUMERO PAYEUR],
        TOTCO [MONTANT QUITTANCE],MPYCO [MONTANT A PAYER],SOLPCO [SOLDE POLICE],SOLDCO [SOLDE ENCAISSEMENT],
        TRY_CONVERT(DATE,CONVERT(VARCHAR(8),DDQCO),112) [DATE QUITTANCE],
        TRY_CONVERT(DATE,CONVERT(VARCHAR(8),DDPCO),112) [DEBUT PERIODE QUITTANCE],
        TRY_CONVERT(DATE,CONVERT(VARCHAR(8),DFECO),112) [FIN PERIODE QUITTANCE],
        TRY_CONVERT(DATE,CONVERT(VARCHAR(8),DCPCO),112) [DATE COMPTABLE],
        CASE WHEN NATCO='B' AND DCRAT_>=DDPCO THEN TRY_CONVERT(DATE,CONVERT(VARCHAR(8),DCRAT_),112)
             WHEN NATCO='B' THEN TRY_CONVERT(DATE,CONVERT(VARCHAR(8),DDPCO),112)
             ELSE TRY_CONVERT(DATE,CONVERT(VARCHAR(8),DCRAT_),112)
        END [DATE COMPTABLE CALCULEE],
        TRY_CONVERT(DATE,CONVERT(VARCHAR(8),DANCO),112) [DATE ANNULATION],
        INENC [STATUT QUITTANCE],NATCO [NATURE QUITTANCE],REDCO [CODE REDACTEUR],
        CASE MRGCO
            WHEN 'B' THEN 'BANCAIRE' WHEN 'C' THEN 'CHEQUE' WHEN 'E' THEN 'ESPECE'
            WHEN 'F' THEN 'RE-EMPLOI (RENTE)' WHEN 'L' THEN 'MOBILE OU NUMERIQUE'
            WHEN 'M' THEN 'MANDAT' WHEN 'R' THEN 'RE-EMPLOI' WHEN 'T' THEN 'TRANSFERT CC'
            WHEN 'V' THEN 'VIREMENT BANCAIRE' WHEN 'X' THEN 'ABANDON CREANCES'
            ELSE MRGCO
        END [MODE DE REGLEMENT],
        PACCO [PERIODICITE],
        TRY_CONVERT(DATE,CONVERT(VARCHAR(8),DCRAT_),112) [DATE CREATION QUITTANCE],
        TRY_CONVERT(DATE,CONVERT(VARCHAR(8),DMDIF_),112) [DATE MODIFICATION],
        'INDIVIDUEL' [SOURCE]
    FROM NSIACIF.JAQUITP WITH(NOLOCK)
    WHERE (CASE WHEN NATCO='B' AND DCRAT_>=DDPCO THEN DCRAT_ WHEN NATCO='B' THEN DDPCO ELSE DCRAT_ END)>=20050101
      AND (CASE WHEN NATCO='B' AND DCRAT_>=DDPCO THEN DCRAT_ WHEN NATCO='B' THEN DDPCO ELSE DCRAT_ END)<=20991231
      AND MPYCO>0
    UNION ALL
    SELECT WNUCO,ANUCO,WNUPO,WNPRO,WUCLI,WPAID,TOTCO,MPYCO,SOLPCO,SOLDCO,
        TRY_CONVERT(DATE,CONVERT(VARCHAR(8),DDQCO),112),
        TRY_CONVERT(DATE,CONVERT(VARCHAR(8),DDPCO),112),
        TRY_CONVERT(DATE,CONVERT(VARCHAR(8),DFECO),112),
        TRY_CONVERT(DATE,CONVERT(VARCHAR(8),DCPCO),112),
        CASE WHEN NATCO='B' AND DCRAT_>=DDPCO THEN TRY_CONVERT(DATE,CONVERT(VARCHAR(8),DCRAT_),112)
             WHEN NATCO='B' THEN TRY_CONVERT(DATE,CONVERT(VARCHAR(8),DDPCO),112)
             ELSE TRY_CONVERT(DATE,CONVERT(VARCHAR(8),DCRAT_),112) END,
        TRY_CONVERT(DATE,CONVERT(VARCHAR(8),DANCO),112),INENC,NATCO,REDCO,
        CASE MRGCO WHEN 'B' THEN 'BANCAIRE' WHEN 'C' THEN 'CHEQUE' WHEN 'E' THEN 'ESPECE'
            WHEN 'F' THEN 'RE-EMPLOI (RENTE)' WHEN 'L' THEN 'MOBILE OU NUMERIQUE'
            WHEN 'M' THEN 'MANDAT' WHEN 'R' THEN 'RE-EMPLOI' WHEN 'T' THEN 'TRANSFERT CC'
            WHEN 'V' THEN 'VIREMENT BANCAIRE' WHEN 'X' THEN 'ABANDON CREANCES'
            ELSE MRGCO END,
        PACCO,
        TRY_CONVERT(DATE,CONVERT(VARCHAR(8),DCRAT_),112),
        TRY_CONVERT(DATE,CONVERT(VARCHAR(8),DMDIF_),112),
        'GROUPE'
    FROM NSIACIF.JPQUITP WITH(NOLOCK)
    WHERE (CASE WHEN NATCO='B' AND DCRAT_>=DDPCO THEN DCRAT_ WHEN NATCO='B' THEN DDPCO ELSE DCRAT_ END)>=20050101
      AND (CASE WHEN NATCO='B' AND DCRAT_>=DDPCO THEN DCRAT_ WHEN NATCO='B' THEN DDPCO ELSE DCRAT_ END)<=20991231
      AND MPYCO>0
)
SELECT
    QB.[NUMERO QUITTANCE],QB.[NUMERO POLICE EXTERNE],
    P.NUMERO_DE_AGENT_COMMERCIAL,P.[NUMERO DE CONVENTION],
    QB.[CODE PRODUIT],QB.[NUMERO POLICE],QB.[NUMERO CLIENT],QB.[NUMERO PAYEUR],
    P.DATE_CREATION_POLICE,P.DATE_EFFET_POLICE,P.DATE_FIN_POLICE,
    QB.[DATE QUITTANCE],QB.[DEBUT PERIODE QUITTANCE],
    QB.[FIN PERIODE QUITTANCE],QB.[DATE COMPTABLE],
    QB.[DATE COMPTABLE CALCULEE],QB.[DATE ANNULATION],
    QB.[DATE CREATION QUITTANCE],QB.[DATE MODIFICATION],
    TRY_CONVERT(DATE,CONVERT(VARCHAR(8),E.ENC_DCRAT),112) DATE_AFFECTATION,
    TRY_CONVERT(DATE,CONVERT(VARCHAR(8),E.ENC_DCRAT),112) DATE_CREATION_ENC,
    CAST(E.ENC_WNRGE AS BIGINT) NUMERO_ENCAISSEMENT_STAFF,
    CAST(E.ENC_WNRGT AS BIGINT) NUMERO_AFFECTATION_ENCAISSEMENT,
    CAST(E.ENC_WNRGA AS BIGINT) NUMERO_ENCAISSEMENT_OU_AFFECTATION,
    CAST(C.PRIME_PURE AS DECIMAL(18,2)) PRIME_PURE,
    CAST(C.CHARGEMENT_GESTION AS DECIMAL(18,2)) CHARGEMENT_GESTION,
    CAST(C.CHARGEMENT_ACQUISITION AS DECIMAL(18,2)) CHARGEMENT_ACQUISITION,
    CAST(C.FRACTIONNEMENT AS DECIMAL(18,2)) FRACTIONNEMENT,
    CAST(C.FRAIS_ACCESSOIRES AS DECIMAL(18,2)) FRAIS_ACCESSOIRES,
    CAST(C.PRIME_COMMERCIALE AS DECIMAL(18,2)) PRIME_COMMERCIALE,
    CAST(C.DROIT_ENTREE AS DECIMAL(18,2)) DROIT_ENTREE,
    CAST(ISNULL(C.PRIME_COMMERCIALE,0)+ISNULL(C.DROIT_ENTREE,0) AS DECIMAL(18,2)) [CHIFFRE D'AFFAIRE BRUTE],
    CAST(QB.[MONTANT QUITTANCE]-(ISNULL(C.PRIME_COMMERCIALE,0)+ISNULL(C.DROIT_ENTREE,0)) AS DECIMAL(18,2)) [FRAIS DE REJET],
    QB.[MONTANT QUITTANCE],QB.[MONTANT A PAYER],QB.[SOLDE POLICE],QB.[SOLDE ENCAISSEMENT],
    QB.[STATUT QUITTANCE],QB.[NATURE QUITTANCE],QB.[CODE REDACTEUR],
    QB.[MODE DE REGLEMENT],QB.[PERIODICITE],QB.[SOURCE]
FROM QUITTANCES_BASE QB
LEFT JOIN CA_DETAILS C ON QB.[NUMERO QUITTANCE]=C.WNUCO AND QB.[NUMERO POLICE]=C.WNUPO AND QB.[SOURCE]=C.TYPE_ENVIRONNEMENT
LEFT JOIN POLICES P    ON QB.[NUMERO POLICE]=P.NUMERO_POLICE AND QB.[SOURCE]=P.DOMAINE
LEFT JOIN ENC E        ON QB.[NUMERO QUITTANCE]=E.ENC_WNUCO AND QB.[SOURCE]=E.ENC_DOMAINE
WHERE QB.[{filtre_date_col}] >= '{date_debut}'
  AND QB.[{filtre_date_col}] <= '{date_fin}'{where_env}{where_lot};"""


# ════════════════════════════════════════════════════════════════
# HELPERS
# ════════════════════════════════════════════════════════════════
def build_conn_str(server, database, driver, uid, pwd, timeout):
    return (
        f"DRIVER={{{driver}}};"
        f"SERVER={server};"
        f"DATABASE={database};"
        f"UID={uid};"
        f"PWD={pwd};"
        f"Timeout={timeout};"
        "TrustServerCertificate=yes;"
    )

def get_connection(server, database, driver, uid, pwd, timeout):
    return pyodbc.connect(build_conn_str(server, database, driver, uid, pwd, timeout))

def test_connection(server, database, driver, uid, pwd, timeout):
    try:
        conn   = get_connection(server, database, driver, uid, pwd, timeout)
        cursor = conn.cursor()
        cursor.execute("SELECT @@SERVERNAME AS srv, DB_NAME() AS db")
        row    = cursor.fetchone()
        conn.close()
        return True, f"{row.srv} / {row.db}"
    except Exception as e:
        return False, str(e)

def nom_csv(date_debut, date_fin, env, lot):
    ts    = datetime.now().strftime("%Y%m%d_%H%M%S")
    d1    = str(date_debut).replace("-", "")
    d2    = str(date_fin).replace("-", "")
    env_l = env.replace(" + ", "_")
    lot_l = {
        "Toutes les quittances":        "TOUTES",
        "Lot 1 — Payees (INENC=O)":     "LOT1_PAYES",
        "Lot 2 — En attente (INENC=N)": "LOT2_ATTENTE",
        "Lot 3 — Annulees":             "LOT3_ANNULES",
    }.get(lot, "TOUTES")
    return f"emissions_{env_l}_{lot_l}_{d1}_{d2}_{ts}.csv"

def alert(msg, kind="info"):
    icons = {
        "info":    '<svg width="16" height="16" fill="none" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10" stroke="#3B82F6" stroke-width="2"/><path d="M12 8v4m0 4h.01" stroke="#3B82F6" stroke-width="2" stroke-linecap="round"/></svg>',
        "success": '<svg width="16" height="16" fill="none" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10" stroke="#22C55E" stroke-width="2"/><path d="M8 12l3 3 5-5" stroke="#22C55E" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
        "error":   '<svg width="16" height="16" fill="none" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10" stroke="#F43F5E" stroke-width="2"/><path d="M8 8l8 8M16 8l-8 8" stroke="#F43F5E" stroke-width="2" stroke-linecap="round"/></svg>',
        "warn":    '<svg width="16" height="16" fill="none" viewBox="0 0 24 24"><path d="M12 3L2 21h20L12 3z" stroke="#F59E0B" stroke-width="2" stroke-linejoin="round"/><path d="M12 10v4m0 4h.01" stroke="#F59E0B" stroke-width="2" stroke-linecap="round"/></svg>',
    }
    st.markdown(
        f'<div class="alert alert-{kind}">{icons.get(kind, "")} <span>{msg}</span></div>',
        unsafe_allow_html=True)

# ── Session defaults ─────────────────────────────────────────────
if "historique" not in st.session_state: st.session_state.historique = []
if "conn_ok"    not in st.session_state: st.session_state.conn_ok    = False
if "conn_info"  not in st.session_state: st.session_state.conn_info  = ""
if "df_preview" not in st.session_state: st.session_state.df_preview = None
if "prev_meta"  not in st.session_state: st.session_state.prev_meta  = {}

st.markdown(CSS, unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════
# SIDEBAR
# ════════════════════════════════════════════════════════════════
with st.sidebar:

    st.markdown(f"""
    <div class="sb-header">
      <img src="data:image/jpeg;base64,{LOGO_NSIA}" alt="NSIA Vie">
      <div class="sb-header-text">
        <div class="sb-header-title">DERA</div>
        <div class="sb-header-sub">Etudes & Recherches Actuarielles</div>
      </div>
    </div>""", unsafe_allow_html=True)

    st.markdown('<div class="sb-section">Connexion SQL Server</div>', unsafe_allow_html=True)
    server   = st.text_input("Serveur",         value=r"10.8.3.9\SUNCOTEDIVOIRE")
    database = st.text_input("Base de donnees", value="SUN_COTEDIVOIRE")
    driver   = st.selectbox("Driver ODBC", [
        "ODBC Driver 17 for SQL Server",
        "ODBC Driver 18 for SQL Server",
        "SQL Server Native Client 11.0",
    ])
    cu, cp = st.columns(2)
    with cu: uid = st.text_input("Utilisateur", value="reportdata")
    with cp: pwd = st.text_input("Mot de passe", value="reportdata$2025", type="password")
    timeout = st.number_input("Timeout (s)", value=600, min_value=30, max_value=3600, step=30)

    if st.button("Tester la connexion", use_container_width=True):
        with st.spinner("Connexion..."):
            ok, msg = test_connection(server, database, driver, uid, pwd, timeout)
        st.session_state.conn_ok   = ok
        st.session_state.conn_info = msg
        if ok:
            st.markdown(f'<div class="conn-status conn-ok">Connecte — {msg}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="conn-status conn-err">{msg}</div>', unsafe_allow_html=True)

    if st.session_state.conn_ok:
        st.markdown(
            f'<div class="conn-status conn-ok">Connecte — {st.session_state.conn_info}</div>',
            unsafe_allow_html=True)
    elif not st.session_state.conn_ok and st.session_state.conn_info == "":
        st.markdown(
            '<div class="conn-status conn-pending">Connexion non testee</div>',
            unsafe_allow_html=True)

    st.markdown('<div class="sb-section">Filtre par date</div>', unsafe_allow_html=True)
    filtre_date = st.selectbox(
        "Type de date",
        ["Date comptable", "Date effet quittance", "Date creation quittance"],
        format_func=lambda x: x,
    )
    filtre_date_col = {
        "Date comptable":          "DATE COMPTABLE CALCULEE",
        "Date effet quittance":    "DEBUT PERIODE QUITTANCE",
        "Date creation quittance": "DATE CREATION QUITTANCE",
    }[filtre_date]
    today, first_month = date.today(), date.today().replace(day=1)
    cd1, cd2 = st.columns(2)
    with cd1: date_debut = st.date_input("Debut", value=first_month, format="DD/MM/YYYY")
    with cd2: date_fin   = st.date_input("Fin",   value=today,       format="DD/MM/YYYY")

    st.markdown('<div class="sb-section">Environnement</div>', unsafe_allow_html=True)
    env = st.radio("env_r", ["INDIVIDUEL + GROUPE", "INDIVIDUEL", "GROUPE"],
                   horizontal=False, label_visibility="collapsed")
    env_key = {"INDIVIDUEL + GROUPE": "ALL", "INDIVIDUEL": "INDIVIDUEL", "GROUPE": "GROUPE"}[env]

    st.markdown('<div class="sb-section">Parametres du lot</div>', unsafe_allow_html=True)
    lot = st.selectbox("Filtre statut", [
        "Toutes les quittances",
        "Lot 1 — Payees (INENC=O)",
        "Lot 2 — En attente (INENC=N)",
        "Lot 3 — Annulees",
    ])
    chunk_size = st.selectbox("Chunk size (lignes / batch CSV)",
        [10000, 25000, 50000, 100000, 200000], index=2,
        format_func=lambda x: f"{x:,}")
    cs, ce = st.columns(2)
    with cs: separator = st.selectbox("Separateur", [";", ",", "|"])
    with ce: encoding  = st.selectbox("Encodage",   ["utf-8-sig", "utf-8", "latin-1", "cp1252"])
    output_dir = st.text_input("Dossier de sortie", value=r"C:/exports/nsia/emissions")

    st.markdown(
        f'<div class="sb-footer">NSIA Vie Assurances · Abidjan<br>Extraction Emissions — NSIACIF</div>',
        unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════
# TOPBAR
# ════════════════════════════════════════════════════════════════
conn_pill = (
    f'<span class="pill pill-ok">Connecte &nbsp;— &nbsp;{server}</span>'
    if st.session_state.conn_ok
    else f'<span class="pill">{server}</span>'
)
db_pill = f'<span class="pill pill-db">{database} &nbsp;· &nbsp;{driver.replace("ODBC Driver ","ODBC ").replace(" for SQL Server","")}</span>'

st.markdown(f"""
<div class="topbar">
  <div class="topbar-brand">
    <img class="topbar-logo" src="data:image/jpeg;base64,{LOGO_NSIA}" alt="NSIA Vie">
    <div class="topbar-divider"></div>
    <div class="topbar-text">
      <p class="topbar-name">Extraction Emissions &nbsp;— &nbsp;<span>NSIACIF</span></p>
      <p class="topbar-sub">Direction des Etudes et Recherches Actuarielles &nbsp;· &nbsp;NSIA Vie Assurances</p>
    </div>
  </div>
  <div class="topbar-right">{conn_pill}{db_pill}</div>
</div>""", unsafe_allow_html=True)


# ── KPI strip ────────────────────────────────────────────────────
delta      = (date_fin - date_debut).days + 1
lot_short  = lot.split("—")[0].strip() if "—" in lot else lot
lot_detail = lot.split("—")[1].strip() if "—" in lot else "Aucun filtre statut"

kc1, kc2, kc3, kc4 = st.columns(4)
with kc1:
    st.markdown(f"""<div class="kpi navy">
      <div class="kpi-label">{filtre_date}</div>
      <div class="kpi-val" style="font-size:18px">{date_debut.strftime('%d/%m')} — {date_fin.strftime('%d/%m/%Y')}</div>
      <div class="kpi-sub">{delta} jour{"s" if delta>1 else ""} d'observation</div>
    </div>""", unsafe_allow_html=True)
with kc2:
    st.markdown(f"""<div class="kpi gold">
      <div class="kpi-label">Environnement</div>
      <div class="kpi-val" style="font-size:18px">{env}</div>
      <div class="kpi-sub">Tables JA / JP — NSIACIF</div>
    </div>""", unsafe_allow_html=True)
with kc3:
    st.markdown(f"""<div class="kpi green">
      <div class="kpi-label">Filtre lot</div>
      <div class="kpi-val" style="font-size:18px">{lot_short}</div>
      <div class="kpi-sub">{lot_detail}</div>
    </div>""", unsafe_allow_html=True)
with kc4:
    st.markdown(f"""<div class="kpi indigo">
      <div class="kpi-label">Chunk size</div>
      <div class="kpi-val">{chunk_size:,}</div>
      <div class="kpi-sub">lignes par batch CSV</div>
    </div>""", unsafe_allow_html=True)

st.write("")

# ── Tabs ─────────────────────────────────────────────────────────
tab_ext, tab_sql, tab_hist = st.tabs(["   Extraction   ", "   Script SQL   ", "   Historique   "])


# ════════════════════════════════════════════════════════════════
# TAB 1 — EXTRACTION
# ════════════════════════════════════════════════════════════════
with tab_ext:
    if date_debut > date_fin:
        alert("La date de debut est posterieure a la date de fin.", "warn")
        st.stop()

    st.markdown("""<div class="sec-head">
      <div class="sec-bar"></div>
      <div class="sec-title">Lancer l'extraction</div>
    </div>""", unsafe_allow_html=True)

    cb1, cb2, cb3 = st.columns([2, 2, 5])
    with cb1:
        btn_extraire = st.button("Extraire vers CSV", type="primary", use_container_width=True)
    with cb2:
        btn_preview  = st.button("Apercu 100 lignes", use_container_width=True)
    with cb3:
        st.markdown(
            f'<div class="path-label">Dossier de sortie</div>' +
            f'<div class="path-badge"><div class="path-badge-dot"></div>{output_dir}</div>',
            unsafe_allow_html=True)

    st.divider()

    d1_str, d2_str = str(date_debut), str(date_fin)

    # ── APERCU ──────────────────────────────────────────────────
    if btn_preview:
        sql_prev  = build_sql(d1_str, d2_str, env_key, lot, filtre_date_col).rstrip(";")
        sql_prev += f"\nORDER BY QB.[{filtre_date_col}] DESC\nOFFSET 0 ROWS FETCH NEXT 100 ROWS ONLY;"
        with st.spinner("Recuperation des donnees..."):
            try:
                conn    = get_connection(server, database, driver, uid, pwd, timeout)
                df_prev = pd.read_sql(sql_prev, conn)
                conn.close()
                st.session_state.df_preview = df_prev
                st.session_state.prev_meta  = {
                    "lignes": len(df_prev),
                    "cols":   len(df_prev.columns),
                    "d1":     date_debut.strftime('%d/%m/%Y'),
                    "d2":     date_fin.strftime('%d/%m/%Y'),
                    "env":    env,
                }
            except Exception as e:
                alert(f"<strong>Erreur :</strong> {e}", "error")
                st.session_state.df_preview = None

    # Afficher le résultat apercu
    if st.session_state.df_preview is not None:
        df_prev  = st.session_state.df_preview
        meta     = st.session_state.prev_meta

        # Génère CSV en mémoire pour téléchargement
        buf = io.StringIO()
        df_prev.to_csv(buf, sep=separator, encoding="utf-8", index=False)
        csv_bytes_prev = buf.getvalue().encode("utf-8-sig")

        # Banner succès
        col_ban, col_dl = st.columns([3, 1])
        with col_ban:
            st.markdown(f"""
            <div class="result-banner">
              <div class="result-banner-left">
                <div class="result-banner-icon">OK</div>
                <div>
                  <div class="result-banner-title">{meta["lignes"]} lignes recuperees &nbsp;· &nbsp;{meta["cols"]} colonnes</div>
                  <div class="result-banner-sub">Periode du {meta["d1"]} au {meta["d2"]} &nbsp;· &nbsp;{meta["env"]}</div>
                </div>
              </div>
            </div>""", unsafe_allow_html=True)
        with col_dl:
            st.download_button(
                "Telecharger le CSV",
                data=csv_bytes_prev,
                file_name=f"apercu_{d1_str}_{d2_str}.csv",
                mime="text/csv",
                use_container_width=True,
            )

        # Tableau stylisé
        st.markdown(f"""
        <div class="table-header">
          <div>
            <div class="table-title">Apercu des donnees</div>
            <div class="table-sub">{meta["lignes"]} lignes affichees &nbsp;· &nbsp;{meta["cols"]} colonnes &nbsp;· &nbsp;cliquez un en-tete pour trier</div>
          </div>
        </div>""", unsafe_allow_html=True)

        # Raccourcir les noms de colonnes pour l'affichage
        col_rename = {
            "NUMERO QUITTANCE":          "N° QUITTANCE",
            "NUMERO POLICE EXTERNE":     "POLICE EXTERNE",
            "NUMERO_DE_AGENT_COMMERCIAL":"AGENT COMM.",
            "NUMERO DE CONVENTION":      "CONVENTION",
            "CODE PRODUIT":              "CODE PRODUIT",
            "NUMERO POLICE":             "N° POLICE",
            "NUMERO CLIENT":             "N° CLIENT",
            "NUMERO PAYEUR":             "N° PAYEUR",
            "DATE_CREATION_POLICE":      "CREATION",
            "DATE_EFFET_POLICE":         "EFFET",
            "DATE_FIN_POLICE":           "FIN",
        }
        df_display = df_prev.rename(columns=col_rename)
        st.dataframe(df_display, use_container_width=True, height=440, hide_index=False)

        if "MONTANT A PAYER" in df_prev.columns:
            st.divider()
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Total MONTANT A PAYER",    f"{df_prev['MONTANT A PAYER'].sum():,.0f} FCFA")
            m2.metric("Total MONTANT QUITTANCE",  f"{df_prev.get('MONTANT QUITTANCE', pd.Series(0)).sum():,.0f} FCFA")
            m3.metric("Payees (O)",     int((df_prev.get("STATUT QUITTANCE", pd.Series()) == "O").sum()))
            m4.metric("En attente (N)", int((df_prev.get("STATUT QUITTANCE", pd.Series()) == "N").sum()))

    elif not btn_preview:
        # Empty state
        st.markdown(f"""
        <div class="empty-state">
          <img class="empty-state-logo" src="data:image/png;base64,{LOGO_SMALL}" alt="">
          <div class="empty-state-title">Pret a extraire</div>
          <div class="empty-state-sub">
            Verifiez la connexion et les parametres du lot, puis lancez un <a href="#">Apercu</a>
            <br>ou l'<a href="#">extraction CSV</a> complete.
          </div>
        </div>""", unsafe_allow_html=True)

    # ── EXTRACTION COMPLETE ──────────────────────────────────────
    if btn_extraire:
        sql_query = build_sql(d1_str, d2_str, env_key, lot, filtre_date_col)
        nom       = nom_csv(date_debut, date_fin, env_key, lot)
        chemin    = os.path.join(output_dir, nom)

        st.markdown("""<div class="sec-head" style="margin-top:1.25rem">
          <div class="sec-bar"></div>
          <div class="sec-title">Progression</div>
        </div>""", unsafe_allow_html=True)

        c_prog, c_kpi = st.columns([3, 1])
        with c_prog:
            ph_status = st.empty()
            ph_bar    = st.progress(0)
            ph_log    = st.empty()
        with c_kpi:
            k_ch = st.empty()
            k_li = st.empty()
            k_te = st.empty()

        logs = []; total = 0; n_chunks = 0; t0 = time.time()

        def log(msg):
            logs.append(f"[{datetime.now():%H:%M:%S}]  {msg}")
            ph_log.code("\n".join(logs[-30:]), language=None)

        try:
            ph_status.markdown(
                '<div class="alert alert-info"><svg width="16" height="16" fill="none" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10" stroke="#3B82F6" stroke-width="2"/><path d="M12 8v4m0 4h.01" stroke="#3B82F6" stroke-width="2" stroke-linecap="round"/></svg> <span>Connexion SQL Server...</span></div>',
                unsafe_allow_html=True)
            log(f"Connexion  ->  {server} / {database}  (UID: {uid})")
            conn = get_connection(server, database, driver, uid, pwd, timeout)
            conn.execute("SET NOCOUNT ON")
            log("Connexion etablie")
            ph_bar.progress(5)

            ph_status.markdown(
                '<div class="alert alert-info"><svg width="16" height="16" fill="none" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10" stroke="#3B82F6" stroke-width="2"/><path d="M12 8v4m0 4h.01" stroke="#3B82F6" stroke-width="2" stroke-linecap="round"/></svg> <span>Execution SQL — CA_DETAILS, ENC, POLICES, QUITTANCES_BASE...</span></div>',
                unsafe_allow_html=True)
            log("Execution SQL — CTEs en cours...")
            reader = pd.read_sql(sql_query, conn, chunksize=chunk_size)
            log("Curseur ouvert — lecture des chunks...")
            ph_bar.progress(12)
            os.makedirs(output_dir, exist_ok=True)

            ph_status.markdown(
                '<div class="alert alert-info"><svg width="16" height="16" fill="none" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10" stroke="#3B82F6" stroke-width="2"/><path d="M12 8v4m0 4h.01" stroke="#3B82F6" stroke-width="2" stroke-linecap="round"/></svg> <span>Ecriture CSV en cours...</span></div>',
                unsafe_allow_html=True)
            entete = True
            for chunk in reader:
                chunk.to_csv(chemin, sep=separator, encoding=encoding,
                             index=False, mode="w" if entete else "a", header=entete)
                entete    = False
                total    += len(chunk)
                n_chunks += 1
                elapsed   = time.time() - t0
                ph_bar.progress(min(12 + int(n_chunks*4), 93))
                log(f"chunk #{n_chunks:04d}   {len(chunk):>8,} lignes   total {total:>12,}   {elapsed:.0f}s")
                k_ch.metric("Chunks",  n_chunks)
                k_li.metric("Lignes",  f"{total:,}")
                k_te.metric("Duree",   f"{elapsed:.0f}s")

            conn.close()
            ph_bar.progress(100)
            elapsed = time.time() - t0
            taille  = os.path.getsize(chemin)/1024/1024 if os.path.exists(chemin) else 0
            log(f"Termine — {total:,} lignes — {taille:.1f} Mo — {elapsed:.0f}s")

            ph_status.markdown(
                f'<div class="alert alert-success"><svg width="16" height="16" fill="none" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10" stroke="#22C55E" stroke-width="2"/><path d="M8 12l3 3 5-5" stroke="#22C55E" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg> ' +
                f'<span><strong>Extraction terminee</strong> — {total:,} quittances en {elapsed:.0f}s<br>' +
                f'<code style="font-size:12px">{chemin}</code> ({taille:.1f} Mo)</span></div>',
                unsafe_allow_html=True)

            st.divider()
            kf1, kf2, kf3, kf4 = st.columns(4)
            kf1.metric("Lignes exportees", f"{total:,}")
            kf2.metric("Taille CSV",       f"{taille:.1f} Mo")
            kf3.metric("Duree totale",     f"{elapsed:.0f}s")
            kf4.metric("Chunks ecrits",    n_chunks)

            if os.path.exists(chemin):
                with open(chemin, "rb") as f: csv_bytes = f.read()
                st.download_button(
                    label=f"Telecharger  —  {nom}",
                    data=csv_bytes, file_name=nom, mime="text/csv",
                    use_container_width=True)

            st.session_state.historique.append({
                "Date":        datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
                "Periode":     f"{date_debut.strftime('%d/%m/%Y')} — {date_fin.strftime('%d/%m/%Y')}",
                "Env":         env_key, "Lot": lot,
                "Lignes":      f"{total:,}", "Taille (Mo)": f"{taille:.1f}",
                "Duree (s)":   f"{elapsed:.0f}", "Fichier": nom,
            })

        except pyodbc.Error as e:
            ph_bar.progress(0)
            ph_status.markdown(
                f'<div class="alert alert-error"><svg width="16" height="16" fill="none" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10" stroke="#F43F5E" stroke-width="2"/><path d="M8 8l8 8M16 8l-8 8" stroke="#F43F5E" stroke-width="2" stroke-linecap="round"/></svg> <span><strong>Erreur ODBC :</strong> {e}</span></div>',
                unsafe_allow_html=True)
            log(f"ERREUR ODBC : {e}")
        except Exception as e:
            ph_bar.progress(0)
            ph_status.markdown(
                f'<div class="alert alert-error"><svg width="16" height="16" fill="none" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10" stroke="#F43F5E" stroke-width="2"/><path d="M8 8l8 8M16 8l-8 8" stroke="#F43F5E" stroke-width="2" stroke-linecap="round"/></svg> <span><strong>Erreur :</strong> {e}</span></div>',
                unsafe_allow_html=True)
            log(f"ERREUR : {e}")


# ════════════════════════════════════════════════════════════════
# TAB 2 — SQL
# ════════════════════════════════════════════════════════════════
with tab_sql:
    st.markdown("""<div class="sec-head">
      <div class="sec-bar"></div>
      <div class="sec-title">Script T-SQL genere — pret pour SSMS</div>
    </div>""", unsafe_allow_html=True)

    sql_txt = build_sql(str(date_debut), str(date_fin), env_key, lot, filtre_date_col)
    ci, cd  = st.columns([3, 1])
    with ci:
        alert(
            f"Serveur <code>{server}</code> &nbsp;&middot;&nbsp; Base <code>{database}</code> "
            f"&nbsp;&middot;&nbsp; UID <code>{uid}</code><br>"
            f"Filtre <strong>{filtre_date}</strong> : "
            f"<strong>{date_debut.strftime('%d/%m/%Y')}</strong> au "
            f"<strong>{date_fin.strftime('%d/%m/%Y')}</strong> "
            f"&nbsp;&middot;&nbsp; {env} &nbsp;&middot;&nbsp; {lot}", "info")
    with cd:
        st.download_button(
            "Telecharger .sql",
            data=sql_txt.encode("utf-8"),
            file_name=f"emissions_{str(date_debut).replace('-','')}_{str(date_fin).replace('-','')}.sql",
            mime="text/plain", use_container_width=True)
    st.code(sql_txt, language="sql")


# ════════════════════════════════════════════════════════════════
# TAB 3 — HISTORIQUE
# ════════════════════════════════════════════════════════════════
with tab_hist:
    st.markdown("""<div class="sec-head">
      <div class="sec-bar"></div>
      <div class="sec-title">Historique des extractions — session courante</div>
    </div>""", unsafe_allow_html=True)

    if not st.session_state.historique:
        alert("Aucune extraction effectuee dans cette session. "
              "Lancez une extraction depuis l'onglet <strong>Extraction</strong>.", "info")
    else:
        df_hist = pd.DataFrame(st.session_state.historique)
        st.dataframe(df_hist, use_container_width=True, hide_index=True)
        st.caption(f"{len(df_hist)} extraction(s) dans cette session.")
        if st.button("Effacer l'historique"):
            st.session_state.historique = []
            st.rerun()
