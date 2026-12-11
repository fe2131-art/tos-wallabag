# wallabag for TOS 7 (TerraMaster App Center package)

A TOS 7 **Docker application package** for
[wallabag](https://www.wallabag.org/) — the open-source
read-it-later application: save web pages from the web interface
and read them later, distraction-free — for TerraMaster NAS
devices running TOS 7.0+.

Single container with embedded SQLite. Packaged from the official
wallabag Docker image on Docker Hub, `wallabag/wallabag:2.6.19`
(package version is 2.6.19).

## License

wallabag is licensed under the **MIT** license (see
`upstream-LICENSE.txt`). There is no commercial carve-out in the
shipped image.

## First run

On first use, sign in with the upstream default account
`wallabag` / `wallabag` and change the password immediately.
Until the password is changed, anyone who can reach the port
could sign in, so keep it on a trusted LAN and do not expose it
beyond the LAN before changing it. Public registration is
disabled.

The TOS data folder holds the embedded SQLite database and the
saved article images. Back the whole TOS data folder up with the
rest of the NAS data.

Only the web interface port is published (18130 → 80).

## Package contents

The submitted package (`wallabag-fe2131art.tar.gz`, attached to
this repository's Releases) follows the TOS 7 Application
Development Guide: `config.ini`, `wallabag-fe2131art.lang`,
`wallabag-fe2131art.svg` and `docker-compose.yml` at the archive
root. Rebuild it deterministically with:

```bash
python3 build_packages.py
```

## Support

- wallabag installation documentation:
  https://doc.wallabag.org/admin/installation/installation/
- wallabag website: https://www.wallabag.org/

## Privacy policy

Privacy policy: this package stores all application data only in its TOS data folder on this NAS. The packager collects no personal data. Retention period: data is retained only until the user deletes it in the application or uninstalls with data deletion; nothing is retained by the packager. User rights: users can access, correct and delete all of their data at any time through the application and the NAS file manager. Deletion channel: delete the data in the application, remove the app data folder in the NAS file manager, or uninstall with data deletion. Third-party sharing: no data is shared with third parties except as stated in the third-party API disclosure below, and the data actually sent at runtime is limited to what that disclosure states. Security measures: keep the NAS and this application updated, protect the NAS account with a strong password, and use the application on a trusted network. Privacy policy URL: https://github.com/fe2131-art/tos-wallabag#privacy-policy

## Third-party API disclosure

Third-party API disclosure: this packaging adds no third-party API calls, analytics or telemetry of its own. Any external connections are made by the upstream application itself as part of its own features (such as integrations, notifications or update checks that the user configures or enables), sending only the data needed for those features to the destinations involved; see the upstream documentation linked above for details.
