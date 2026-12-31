FROM blood-toolchain:0.0.28
RUN apt-get update -qq && apt-get install -y -qq --no-install-recommends gcc libc6-dev ca-certificates curl python3 >/dev/null
RUN curl --proto '=https' -fsSL https://sh.rustup.rs -o /tmp/r.sh && sh /tmp/r.sh -y --profile minimal -c clippy >/dev/null 2>&1 && ln -s /root/.cargo/bin/* /usr/local/bin/ && cargo --version && cargo clippy --version
RUN curl -fsSL https://claude.ai/install.sh -o /tmp/i.sh && bash /tmp/i.sh >/dev/null && ln -s /root/.local/bin/claude /usr/local/bin/claude && claude --version
