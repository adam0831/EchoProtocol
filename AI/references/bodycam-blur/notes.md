# See a little blur during a fast turn

| Source | What it shows |
|---|---|
| [RED shutter controls](https://docs.red.com/955-0190_v1.5/955-0196_V1.5%20Rev-A_RED_PS_KOMODO_Operation_Guide/Content/4_Menus/Image_LUT/Shutter.htm) | A longer exposure records more motion within a frame. |
| [GoPro low-light motion experiments](https://gopro.com/en/ca/news/hero7-black-hypersmooth-lowlight-update) | Motion during longer exposures produces softness even with stabilization. |
| [Exposure trajectory from motion blur](https://arxiv.org/abs/2010.02484) | A blurred image encodes movement across the time when the shutter is open. |
| [Measured shutter mode differences](https://openaccess.thecvf.com/content/ICCV2023/html/Ji_Rethinking_Video_Frame_Interpolation_from_Shutter_Mode_Induced_Degradation_ICCV_2023_paper.html) | Moving images have measurable blur and rolling distortion. Keep the game effect simple. |
| [Epic motion blur properties](https://dev.epicgames.com/documentation/unreal-engine/post-process-effects-in-unreal-engine?lang=en-US) | The engine can keep blur strength small and normalize the shutter to a target frame rate. |

The resting view stays sharp. A fast turn adds a short, restrained blur, then clears as soon as the aim stops moving.
