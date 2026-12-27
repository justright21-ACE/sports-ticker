class SamsungTVWS:
    def __init__(s, host, port, token_file, name, timeout): s.port=port
    def open(s):
        if s.port==8002: return
    def app_list(s): return [{'name':'Netflix','appId':'3201907018807x'},{'name':'Internet','appId':'org.tizen.browser'}]
    def rest_app_run(s,a):
        print('rest',a)
        if a!='org.tizen.browser': raise RuntimeError('404')
    def run_app(s,a,t,m): print('run',a,t,m)
    def close(s): pass
