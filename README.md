OK we might need to adjust a few things I am realizing this structure may not be proper for our needs to accomplish the overall goal and we need to add sections/pages for this to work properly. Please see descriptions below of the different sections and suggest new folders or changes as needed

Overview this is a way to add RTSP stream into a respotiory and allow for scheduling recordings to be performed by our system with a few extra bells and whistles as detailed below

Sections
[CAMERAS][RECORDING][EVENTS][SCHEDULING][VIDEOS][HIGHLIGHTS][CONTROL]

[Cameras]
[[Add a Camera]]
This is where the user can add cameras using an IP address
The user should be able to add the following details to be associated with the entry but are not required [camera name][group][location][notes]
[[Camera Management]]
When a camera is added it should be displayed under the add camera section in a Camera Management section that has the ability to search based on the details of the camera added, filtering and sorting while allowing a user to edit, remove or see statistic about the stream health - when editing it should move the data back to the camera add area for modification and when saved simply update the existing entry
This should also feature the ability to export AND import the current cameras as a JSON

[RECORDING]
[[Global Settings]]
This is where the user will have the option at the top to globally select the recording details for our output files (MP4/MKV), the default recording location ./recordings/ , and a global segmentation option in minute with 10 being the default meaning any recorded video will segment every ten minutes
[[Per Camera Settings]]
Below the global section should be a list of the current cameras added from the [[CAMERA MANAGEMENT]] that using an an accordian drop down displays the same recording options presented in [Global Settings] but on a per camera basis allowing the user to override the global settings. Each camera entry should also have a checkbox, clicked by default, that is for selecting the use of the [Global Settings]
We will use these rules on a global or per camera basis to determine how we record the streams content.

[EVENTS]
[[Add Event]]
This is where someone can pre schedule specific events that we will later use under [SCHEDULING] to actually schedule recordings. At the top we should have a section to define an event name a start time and date and an end time and date and be able to add an image if desired as well as a location with an ADD EVENT button
[[Manage Events]]
When an event is added it should be displayed under the [[Add Event]] section that has the ability to search based on the details of the event added, filtering and sorting while allowing a user to edit, remove
We will use the list of scheduled events on the [SCHEDULING] section\
This should also feature the ability to export AND import the current events as a JSON or a nicely formatted PDF


[SCHEDULING]
We should have two modes of operation for scheduling that should occupy the same area at the top depending on which mode is selected
[[Manual Scheduling]][[Event Scheduling]] and will present different scheduling options
[[Manual Scheduling]] - if selected
This allows the user to add a name, select a start date and time, an end dat and time and to select from the list of cameras from [[CAMERA MANAGEMENT]] *they can select any amount of cameras* and then click schedule recording to add the manually created scheduled recording to the [[Scheduling Management]] section
[[Event Scheduling]] - if selected
This will present the list of scheduled events from [[Event Management]] where the user can select one option, they should also see a list of cameras from [[CAMERA MANAGEMENT]] *they can select any amount of cameras* and then click schedule recording to add the event based scheduling to our [[Scheduling Management]] section below
[[Scheduling Management]]
When an event or manually entered event is added it should be displayed at the bottom and that has the ability to search based on the details of the event added, filtering and sorting while allowing a user to edit, remove
This should also feature the ability to export AND import the current Schedule as a JSON or a nicely formatted PDF

[VIDEOS]
Any scheduled or event based recordings will display here automatically
This should allow for heavy filtering based on cameras, name, events, locations, date and time and allow for selections of multiple criteria to easily filter through recorded video content
Any displayed video should allow the user to preview the content in a larger view, have the ability play/pause, ffw per frame, rew per frame, ePTZ over the video when paused or playing.
It should show a timeline for scrubbing through the content where we will display identifiers when we detect irregular iframe patterns in the recorded content. each video should also display a download option to save to new a location and the ability to export a timeline config to match the video file for video editing (currently OTIO)

[HIGHLIGHTS]
This should allow for heavy filtering based on cameras, name, events, locations, date and time and allow for selections of multiple criteria to easily filter through recorded video content. This should also present the user with the ability to define, based on one of four irregular triggers detected, a total time in seconds that will we try to clip from the larger content prior to the detected trigger and post the detected trigger... maybe like [PRE TIME] A [POST TIME] - [PRE TIME] B [POST TIME] - [PRE TIME] C [POST TIME] - [PRE TIME] D [POST TIME] where in our [TRIGGER] section the titles of ABCD can be changed. When they click apply the system will find all of the videos meeting the search and filtering criteria then analyze the filtered video files to identify the location in the video content that matches each of the trigger patterns in iFrames and displays us highlight clips from the larger video files noting there might be the same trigger multiple times in one video file and that is normal each should be clipped out. Any displayed video should allow the user to preview the content in a larger view, have the ability play/pause, ffw per frame, rew per frame, ePTZ over the video when paused or playing.
It should show a timeline for scrubbing through the content where we will display identifiers when we detect irregular iframe patterns in the recorded content. each video should also display a download option to save to new a location and the ability to export a timeline config to match the video file for video editing (currently OTIO)


[CONTROL]
This is where we will allow a user to create multiple saved interfaces that offer a share link to see the specific created interface.

The user should be able to create simple web based interfaces that all are almost identical in appearance other than number of displayed buttons and titles... the real changes will be what cameras each button is told to send the iframe trigger pattern to

The basic interface simply displays the event it is tied to and the associated info (start and stop time) and then in a grid displays four buttons unless less are configured with the default titles A, B, C, D

The user should be able to create and manage the control interfaces

When creating a new interface it should require a name, select from list of schedule things from [[Scheduling Management]]
The user should see the default interface but they should be able to remove buttons or add buttons up to 4 max, they should be able to change the titles of the buttons, they also should have a way to get a list of the cameras available to their scheduled event and be able to assign any of the cameras, or multiple cameras, to be associated with sending the associated A, B, C or D iframe trigger command patterns when the button is clicked
They should be able to save the design and see it in the management section with sorting and filtering with the ability to copy a link to the generated page that could be shared for use from someone on the same network from a mobile device.


[SETTINGS]
For future use 


other info
Trigger    I-Frame Count    Interval Between Sending
   A                    2                               50ms
   B                    3                               50ms
   C                    4                               50ms
   D                    5                               50ms

iFrame Trigger Stream 1 “81 0b 01 04 0d 00 ff”
iFrame Trigger Stream 2 “81 0b 01 04 0d 01 ff”

