# Changelog

## [0.2.0](https://github.com/meetecho/juturna_nodes/compare/juturna-nodes-v0.1.1...juturna-nodes-v0.2.0) (2026-12-02)


### ⚠ BREAKING CHANGES

* give every node its own extra and drop the node dependencies from the base install
* give each node with heavy dependencies its own extra, grouped in audio, video and all

### Features

* add the video nodes with video capture and yolox on onnx runtime ([225c08f](https://github.com/meetecho/juturna_nodes/commit/225c08f74592a4657a6b2667dab56ab3cac1cb3e))
* add the voice assistant nodes with sherpa-onnx, ollama and sound ([6bee055](https://github.com/meetecho/juturna_nodes/commit/6bee05562a90a7f13662cdc26e5810c21f93968f))
* give each node with heavy dependencies its own extra, grouped in audio, video and all ([2e11c29](https://github.com/meetecho/juturna_nodes/commit/2e11c292e18dcb6ed4282f650a2c55b6e7ea80b3))
* give every node its own extra and drop the node dependencies from the base install ([47858bc](https://github.com/meetecho/juturna_nodes/commit/47858bc97b293f23d0a71d36f071a0dd3c7eca74))
* **prompter_ollama:** stream the answer sentence by sentence ([35e3913](https://github.com/meetecho/juturna_nodes/commit/35e3913748e180bf5691c03481b8f835b0abb456))


### Bug Fixes

* **detector_yolo:** feed bgr to the model, add meta detections and default to cpu ([52dc94e](https://github.com/meetecho/juturna_nodes/commit/52dc94e539788b495e0437f3b8fa294e10c8433f))
* **detector_yolo:** feed bgr to the model, add meta detections and default to cpu ([02e792b](https://github.com/meetecho/juturna_nodes/commit/02e792b0266cd9fa59bcc4f94b33309002af2118))
* **detector_yolox:** keep a box only when its best class is a target ([2b59e94](https://github.com/meetecho/juturna_nodes/commit/2b59e94f9c8b0cd3ab6cae9d95b11bf87932a6d6))
* **file_watcher:** filter events by pattern and send a json-safe payload ([2e6dd22](https://github.com/meetecho/juturna_nodes/commit/2e6dd225e4ba3398d6a481e8a24cbb479014f22e))
* **file_watcher:** filter events by pattern and send a json-safe payload ([35bb557](https://github.com/meetecho/juturna_nodes/commit/35bb5578ba3f4ae4197fcfe646fe4c8637a7276a))
* **json_http:** accept json with parameters, answer 400 or 413 to bad requests, time out silent clients ([e43297e](https://github.com/meetecho/juturna_nodes/commit/e43297ec112f781a136b661f9e2ffad241f47231))
* **json_http:** accept json with parameters, answer 400 or 413 to bad requests, time out silent clients ([6fb69df](https://github.com/meetecho/juturna_nodes/commit/6fb69df78d4259446ec2a9d639990cd86c244566))
* **mic_source:** fail the warmup with push-to-talk on Windows ([a4bb360](https://github.com/meetecho/juturna_nodes/commit/a4bb360030b489666700be57da1c082f0d765ea6))
* **models:** abort a download as soon as it exceeds the expected size ([64b9751](https://github.com/meetecho/juturna_nodes/commit/64b9751cf8a98e20f01ed16a63888bf1be517387))
* Mongo credentials in the log, remote TranscriberWhisper, node restart ([eb0c8fe](https://github.com/meetecho/juturna_nodes/commit/eb0c8fe2772a1f137f4b1267da6fc01732f03f01))
* **nodes:** make the source and sender nodes restartable ([f013d67](https://github.com/meetecho/juturna_nodes/commit/f013d673123ae0627b72edd8180fca4dabbc7e89))
* **notifier_http:** serialise each message once and warn on failed deliveries ([e9b5acf](https://github.com/meetecho/juturna_nodes/commit/e9b5acf7f38881cbdd6d57aae7c264b52b20a01a))
* **notifier_http:** serialise each message once and warn on failed deliveries ([c1a5e38](https://github.com/meetecho/juturna_nodes/commit/c1a5e38cac21d394a635efc0f9dd8c939c6d6773))
* **notifier_mongo:** stop logging the MongoDB URI ([00a2fa0](https://github.com/meetecho/juturna_nodes/commit/00a2fa0bca886c2f749adfbd386cbd49b38b82a2))
* **notifier_udp:** always encode in base64 and send exactly the fragments a message needs ([f29557b](https://github.com/meetecho/juturna_nodes/commit/f29557b3e31921ad7458a08e2f4a6b38ffb0eee0))
* **notifier_udp:** always encode in base64 and send exactly the fragments a message needs ([3ff8430](https://github.com/meetecho/juturna_nodes/commit/3ff8430d58c1c01cd770a8a902b6c13fb7a8a3ad))
* **speaker_sink:** silence the speaker at once on stop, dropping the queued audio ([8e6e48b](https://github.com/meetecho/juturna_nodes/commit/8e6e48b1c10f2d56c513b27a1e65f21dac7c6958))
* **transcriber_whisper:** keep the buffers in the node state ([d2e26d3](https://github.com/meetecho/juturna_nodes/commit/d2e26d3fe6bb1bb4a82d9420f5351fd1febf8f98))
* **transcriber_whisper:** keep the words of audio without speech timestamps ([efccd72](https://github.com/meetecho/juturna_nodes/commit/efccd72475114a0fadd7f09ebaf088977a59570e))
* **transcriber_whisper:** keep the words of audio without speech timestamps ([be3e544](https://github.com/meetecho/juturna_nodes/commit/be3e544927250613d225314f48498d6eab96f9da))
* **video_capture:** keep a late frame on stop and take the pause from the first stop ([e3afed8](https://github.com/meetecho/juturna_nodes/commit/e3afed86d29727cd09d0f53fb00411f2e96875fd))
* **video_capture:** resume file playback in real time after a restart, without losing a frame ([beab42e](https://github.com/meetecho/juturna_nodes/commit/beab42e3715bab5e0ba878c01ffa1c38186cf61c))
* **video_rtp:** decode packets without a dts, so default libx264 streams give frames ([ab45f9c](https://github.com/meetecho/juturna_nodes/commit/ab45f9c9352749aacc06b7759201f1622dd88645))
* **video_rtp:** keep the probed packets, decode by slices and time out the open ([fe5e917](https://github.com/meetecho/juturna_nodes/commit/fe5e91711f3b78227288a2526049dd7b452ef4c7))
* **video_rtp:** keep the probed packets, decode by slices and time out the open ([3f2b73d](https://github.com/meetecho/juturna_nodes/commit/3f2b73d60c4ad07fdbe7978276c030b349449835))
* **video_rtp:** match the sdp fmtp to the codec and decode h264 packets without a dts ([391130c](https://github.com/meetecho/juturna_nodes/commit/391130cdcb610fd45ac6baf4c19bc58603da9070))
* **video_rtp:** write the h264 fmtp line in the sdp only for h264 ([511c1af](https://github.com/meetecho/juturna_nodes/commit/511c1af4fe8531e2feb29065d213da699fd01f0d))


### Documentation

* describe video_rtp and detector_yolo, and the cost of the whisper buffer ([eead6d9](https://github.com/meetecho/juturna_nodes/commit/eead6d95b59c4c8fb58641d6203a020c380fd37c))
* fix the license, cache and README references in the node docs ([cb94fd3](https://github.com/meetecho/juturna_nodes/commit/cb94fd3bc11b4a66dd0fa8e6f5d253ef770d5f3e))
* **nodes:** drop the measurements from the node docs ([7c5fd5f](https://github.com/meetecho/juturna_nodes/commit/7c5fd5f68c713c279cd7f94ab2f95ce8b8176c8a))
* **prompter_ollama:** say when an interrupted answer stops ([c31a05e](https://github.com/meetecho/juturna_nodes/commit/c31a05e5cf93e6c6cf1833b0d01787953fe78062))
* state the licenses of every node and fix the overview and contribute pages ([76e4665](https://github.com/meetecho/juturna_nodes/commit/76e46656782470b1a2b9df508aab26df052305da))
* **video_rtp:** describe the open timeout and the slice decoding ([d0a193d](https://github.com/meetecho/juturna_nodes/commit/d0a193dedf79d0c0f6fb14f1de85f0e448196bc0))
* **video_rtp:** drop the VP8 test note ([7c0078a](https://github.com/meetecho/juturna_nodes/commit/7c0078a7b01ca7803d31184c47be0fd23043a3a1))


### Code Refactoring

* **prompter_ollama:** stop the answer with a node event, not the core's private one ([43f39f8](https://github.com/meetecho/juturna_nodes/commit/43f39f83f8c12af571304d033264b86c5234a43e))

## 0.1.1 (2026-11-17)


### ⚠ BREAKING CHANGES

* **warp:** needs a juturna version with remote protocol 1, on both sides. The default `grpc_port` is 50051 instead of 50080.
* **warp:** support sticky and stateless remote services

### Features

* **nodes:** add browser_input and browser_output nodes ([f2aa885](https://github.com/meetecho/juturna_nodes/commit/f2aa885870cc99f2a37ea6ec693ab31e2dc2c506))
* **notifier_console:** add a sink that prints messages on the terminal ([7e0486b](https://github.com/meetecho/juturna_nodes/commit/7e0486b49b566222c11ddecbb2fd146084417377))
* **notifier_console:** add a sink that prints messages on the terminal ([216e95e](https://github.com/meetecho/juturna_nodes/commit/216e95e5a030dfb555debb148e64d144d62bf818))
* **warp:** leave out the values that cannot be sent ([485ad00](https://github.com/meetecho/juturna_nodes/commit/485ad003355b70c91066e65be6a4b9112c70a239))
* **warp:** speak version 1 of the remote protocol, with a session ([40eef67](https://github.com/meetecho/juturna_nodes/commit/40eef677b7066f9c97f68bafbe87538d0bb1a01d))
* **warp:** support sticky and stateless remote services ([b8e11ce](https://github.com/meetecho/juturna_nodes/commit/b8e11ce21c2054fbb248540781d2180fd926928a))


### Bug Fixes

* **audio_file:** set payload start/end in seconds ([1254510](https://github.com/meetecho/juturna_nodes/commit/12545109200b74c1716789dff66bd8958cb8c57c))
* **audio_file:** set payload start/end in seconds ([f7d7c54](https://github.com/meetecho/juturna_nodes/commit/f7d7c546f955178551d47c12b719e42a3ed63f13))
* **audio_file:** stop passing metadata_errors to av.open, removed in pyav 19 ([d9a713a](https://github.com/meetecho/juturna_nodes/commit/d9a713a6e889b0b3c9a343ffcc21d16985a38e35))
* **audio_file:** stop passing metadata_errors to av.open, removed in pyav 19 ([127e5c0](https://github.com/meetecho/juturna_nodes/commit/127e5c02e5173eb497c9db5a96d133cc32439187))
* **audio_rtp:** count every channel in stereo chunks and their duration ([7d5d536](https://github.com/meetecho/juturna_nodes/commit/7d5d536cafea0db139d1ccb62616e39e6629495e))
* **audio_rtp:** count every channel in stereo chunks and their duration ([a5fd6cc](https://github.com/meetecho/juturna_nodes/commit/a5fd6ccb91e3005e84fa1de8627e1402c17ebe7e))
* **audio_rtp:** enlarge the socket buffer so bursts of packets are not dropped ([1303a49](https://github.com/meetecho/juturna_nodes/commit/1303a4945d4f1c9d6fc298084fde179e2d43a0b7))
* **audio_rtp:** keep the packets read while probing the stream ([5eb1a41](https://github.com/meetecho/juturna_nodes/commit/5eb1a4190535a23085754da26a88a1869c218250))
* **audio_rtp:** keep the sample format of mono audio instead of averaging into float64 ([ae0675b](https://github.com/meetecho/juturna_nodes/commit/ae0675b0c4f555af424161d4056e4b41ce9f3aab))
* **audio_rtp:** keep the sample format of mono audio instead of averaging into float64 ([77921c7](https://github.com/meetecho/juturna_nodes/commit/77921c77c7dbafc9be922994553faa58a9e682cb))
* **audio_rtp:** retry when the input cannot be opened instead of killing the worker ([e947ed2](https://github.com/meetecho/juturna_nodes/commit/e947ed2451b434cdd2ad2d3132233b1595e1988c))
* **audio_rtp:** stop losing packets, stop quickly and retry a busy port ([fdce7d4](https://github.com/meetecho/juturna_nodes/commit/fdce7d4e48e91e1291d702789771fe4d2cfe7824))
* **audio_rtp:** time out opening an idle input so stop returns quickly ([efb6d81](https://github.com/meetecho/juturna_nodes/commit/efb6d8153a398f19fb25c6df19d229d4e5937c69))
* **audio_rtp:** use logger.warning instead of the deprecated warn ([e7e5831](https://github.com/meetecho/juturna_nodes/commit/e7e5831e482b9cc2a92c7c9421e49b0066fc109f))
* **browser:** add support for v3 approach ([d53ca5d](https://github.com/meetecho/juturna_nodes/commit/d53ca5d48cb857e3978fd653709bbfe244ef0594))
* checking ultralytics format before setting params, fixed size bug for videortp ([b55dd0c](https://github.com/meetecho/juturna_nodes/commit/b55dd0c96173da1dc6aa7bc458ac48431415cbcb))
* checking ultralytics format before setting params, fixed size bug for videortp ([44df29a](https://github.com/meetecho/juturna_nodes/commit/44df29a3655d9d774fa7ec4f725bdc5beb1b8b94))
* **nodes:** stop using core symbols removed in juturna 3.0.0 ([a1f327b](https://github.com/meetecho/juturna_nodes/commit/a1f327b2ca00578f00b1fe3e56c22386a8ef34e9))
* **nodes:** stop using core symbols removed in juturna 3.0.0 ([892beca](https://github.com/meetecho/juturna_nodes/commit/892beca3101739e37a7a22a964b51e8646cc5de0))
* **warp:** report the values left out once per node ([909d0f5](https://github.com/meetecho/juturna_nodes/commit/909d0f50195a0fc27134e2822a9e1d193d721383))


### Documentation

* **audio_rtp:** drop the transcriber name and the system ffmpeg line ([aa57f84](https://github.com/meetecho/juturna_nodes/commit/aa57f84bdca50ec7e1c489f5f283f0f2f72ecc7b))
* **audio_rtp:** rewrite the README for the current node ([fd9e053](https://github.com/meetecho/juturna_nodes/commit/fd9e053138c0b8815b5f71320babb7f5b1cccc35))
* **audio_rtp:** sync the catalogue page with the readme ([09b66be](https://github.com/meetecho/juturna_nodes/commit/09b66be9eb8fa27f325653ac86564ff34f2ae82d))
* fix the node docs the code contradicts ([a19b6ce](https://github.com/meetecho/juturna_nodes/commit/a19b6cec8d6c8c9df6026cf1c31a5003e773234d))
* fix the node docs the code contradicts ([bb9d78f](https://github.com/meetecho/juturna_nodes/commit/bb9d78f0cd3ac1980ab657b09bb9d82d836b74bf))
* **nodes:** document the browser nodes ([742a6b5](https://github.com/meetecho/juturna_nodes/commit/742a6b59dec09c4c0b0e63bce667c011a05c8fba))
* stop asking for system ffmpeg for the av nodes ([49bfe60](https://github.com/meetecho/juturna_nodes/commit/49bfe60100d03f238342138d6652b243a0d84689))
* **warp:** describe the single warning for values left out ([87e4584](https://github.com/meetecho/juturna_nodes/commit/87e4584acb567f067b9d84e28dd6c8859270bfcc))

## Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).
