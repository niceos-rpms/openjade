Name:           openjade
Version:        1.3.2
Release:        1%{?dist}
Summary:        A DSSSL implementation
Summary(ru):    Реализация DSSSL
License:        DMIT
URL:            http://openjade.sourceforge.net/
Source0:        http://download.sourceforge.net/openjade/openjade-%{version}.tar.gz
Patch0:         https://www.linuxfromscratch.org/patches/blfs/12.4/openjade-1.3.2-upstream-1.patch

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

# RU: Историческое имя (совместимость).
# EN: Historical name (compatibility).
Provides:       jade = %{version}-%{release}

BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  opensp-devel
BuildRequires:  perl
BuildRequires:  perl(Getopt::Std)
BuildRequires:  perl(POSIX)
BuildRequires:  sgml-common

Requires:       sgml-common

%description
OpenJade implements the ISO/IEC 10179:1996 DSSSL standard (Document Style
Semantics and Specification Language). It processes SGML or XML documents and
can produce a variety of output formats such as XML, RTF, TeX, MIF, and others.

%description -l ru
OpenJade — реализация стандарта DSSSL ISO/IEC 10179:1996 (Document Style
Semantics and Specification Language). Обрабатывает SGML- или XML-документы и
может формировать различные форматы вывода, включая XML, RTF, TeX, MIF и другие.

%prep
%autosetup -n %{name}-%{version} -p1

# RU: BLFS: исправление проблемы компиляции с perl-5.16+.
# EN: BLFS: fix compilation issue with perl-5.16+.
sed -i -e '/getopts/{N;s#&G#g#;s#do .getopts.pl.;##;}' \
       -e '/use POSIX/ause Getopt::Std;' msggen.pl

%build
# RU: BLFS/rhbz: известная проблема с оптимизациями (segfault / lifetime-dse).
# EN: BLFS/rhbz: known optimization issue (segfault / lifetime-dse).
export CXXFLAGS="${CXXFLAGS:--O2 -g} -fno-lifetime-dse"

%configure \
    --mandir=/usr/share/man                      \
    --enable-http                                \
    --disable-static                             \
    --enable-default-catalog=/etc/sgml/catalog   \
    --enable-default-search-path=/usr/share/sgml \
    --datadir=/usr/share/sgml/openjade-%{version}

# RU: (Опционально, но разумно в RPM-мире) удаляем rpath из libtool.
# EN: (Optional, but RPM-friendly) remove rpath from libtool.
sed -i 's|^hardcode_libdir_flag_spec=.*|hardcode_libdir_flag_spec=""|g' libtool
sed -i 's|^runpath_var=LD_RUN_PATH|runpath_var=DIE_RPATH_DIE|g' libtool

%make_build

%install
make install DESTDIR=%{buildroot}
make install-man DESTDIR=%{buildroot}

# RU: BLFS: jade -> openjade (bin + man).
# EN: BLFS: jade -> openjade (binary + man).
ln -sf openjade %{buildroot}%{_bindir}/jade
echo ".so man1/openjade.1" > %{buildroot}%{_mandir}/man1/jade.1

# RU: BLFS: совместимость библиотек (symlink'и).
# EN: BLFS: library compatibility (symlinks).
ln -sf libogrove.so   %{buildroot}%{_libdir}/libgrove.so
ln -sf libospgrove.so %{buildroot}%{_libdir}/libspgrove.so
ln -sf libostyle.so   %{buildroot}%{_libdir}/libstyle.so

# RU: BLFS: DSSSL-файлы.
# EN: BLFS: DSSSL files.
install -d %{buildroot}%{_datadir}/sgml/%{name}-%{version}
install -m 0644 dsssl/catalog %{buildroot}%{_datadir}/sgml/%{name}-%{version}/
install -m 0644 dsssl/*.{dtd,dsl,sgm} %{buildroot}%{_datadir}/sgml/%{name}-%{version}/

# RU: BLFS: каталоги sgml-common (openjade-%{version}.cat + openjade.cat).
# EN: BLFS: sgml-common catalogs (openjade-%{version}.cat + openjade.cat).
install -d %{buildroot}%{_sysconfdir}/sgml
: > %{buildroot}%{_sysconfdir}/sgml/%{name}-%{version}.cat
ln -sf %{name}-%{version}.cat %{buildroot}%{_sysconfdir}/sgml/%{name}.cat

# RU: Чистим libtool-мусор (а *.so НЕ трогаем — нужны BLFS-совместимые symlink’и).
# EN: Remove libtool junk (do NOT touch *.so — BLFS-compatible symlinks are required).
find %{buildroot}%{_libdir} -name '*.la' -delete

%post
/sbin/ldconfig

# RU: BLFS: подключить каталог OpenJade в /etc/sgml/openjade-%{version}.cat.
# EN: BLFS: add OpenJade catalog to /etc/sgml/openjade-%{version}.cat.
%{_bindir}/install-catalog --add %{_sysconfdir}/sgml/%{name}-%{version}.cat \
    %{_datadir}/sgml/%{name}-%{version}/catalog >/dev/null 2>/dev/null || :

# RU: BLFS: подключить DocBook в каталог OpenJade (если DocBook установлен).
# EN: BLFS: add DocBook to the OpenJade catalog (if DocBook is installed).
if [ -f %{_sysconfdir}/sgml/sgml-docbook.cat ]; then
    %{_bindir}/install-catalog --add %{_sysconfdir}/sgml/sgml-docbook.cat \
        %{_sysconfdir}/sgml/%{name}-%{version}.cat >/dev/null 2>/dev/null || :
fi

%preun
# RU: $1 == 0: финальное удаление пакета.
# EN: $1 == 0: final package removal.
if [ "$1" -eq 0 ]; then
    # RU: Снять DocBook из каталога OpenJade (если был).
    # EN: Remove DocBook from the OpenJade catalog (if it was added).
    %{_bindir}/install-catalog --remove %{_sysconfdir}/sgml/sgml-docbook.cat \
        %{_sysconfdir}/sgml/%{name}-%{version}.cat >/dev/null 2>/dev/null || :

    # RU: Снять каталог OpenJade.
    # EN: Remove OpenJade catalog.
    %{_bindir}/install-catalog --remove %{_sysconfdir}/sgml/%{name}-%{version}.cat \
        %{_datadir}/sgml/%{name}-%{version}/catalog >/dev/null 2>/dev/null || :

    # RU: install-catalog иногда удаляет файл; создаём снова, чтобы RPM не ругался.
    # EN: install-catalog may delete the file; recreate it to keep RPM satisfied.
    : > %{_sysconfdir}/sgml/%{name}-%{version}.cat
fi

%postun
/sbin/ldconfig

%files
%doc jadedoc/* dsssl/README.jadetex
%doc README VERSION
%license COPYING

# RU: Файл изменяется install-catalog; игнорируем verify-атрибуты, как в исходном spec.
# EN: The file is modified by install-catalog; ignore verify attributes as in the original spec.
%verify(not size filedigest mtime) %config(noreplace) %{_sysconfdir}/sgml/%{name}-%{version}.cat
%{_sysconfdir}/sgml/%{name}.cat

%{_bindir}/openjade
%{_bindir}/jade

%attr(0755,root,root) %{_libdir}/*.so.*
%{_libdir}/libgrove.so
%{_libdir}/libspgrove.so
%{_libdir}/libstyle.so
%{_libdir}/libogrove.so
%{_libdir}/libospgrove.so
%{_libdir}/libostyle.so

%{_mandir}/man1/openjade.1*
%{_mandir}/man1/jade.1*

%{_datadir}/sgml/%{name}-%{version}

%changelog
* Tue Jan 20 2026 NiceOS Team <niceos@ncsgp.ru> - 1.3.2-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
