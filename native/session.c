// TTox.Tech · contact@ttox.tech · www.ttox.tech
#include <pipewire/impl-module.h>
#include <pipewire/pipewire.h>
#include <stdlib.h>

struct session {
    struct pw_thread_loop *loop;
    struct pw_context *context;
};
void sonix_close(struct session *s) {
    if (!s)
        return;
    if (s->loop)
        pw_thread_loop_stop(s->loop);
    if (s->context)
        pw_context_destroy(s->context);
    if (s->loop)
        pw_thread_loop_destroy(s->loop);
    free(s);
    pw_deinit();
}
struct session *sonix_open(const char *configuration) {
    struct session *s = calloc(1, sizeof(*s));
    if (!s)
        return NULL;
    pw_init(NULL, NULL);
    s->loop = pw_thread_loop_new("sonix-session", NULL);
    if (!s->loop)
        goto fail;
    s->context = pw_context_new(pw_thread_loop_get_loop(s->loop), NULL, 0);
    if (!s->context)
        goto fail;
    if (!pw_context_load_module(s->context, "libpipewire-module-filter-chain", configuration, NULL))
        goto fail;
    if (pw_thread_loop_start(s->loop) < 0)
        goto fail;
    return s;
fail:
    sonix_close(s);
    return NULL;
}
