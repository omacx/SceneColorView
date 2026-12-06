# Defer until projects have called ly_enable_gems. Merely adding the Gem's
# directory to a source-engine configure must not change any project files.
include_guard(GLOBAL)
set_property(GLOBAL PROPERTY SCENECOLORVIEW_PYTHON_COMMAND "${LY_PYTHON_CMD}")
set_property(GLOBAL PROPERTY SCENECOLORVIEW_CONFIGURED_PROJECTS "${LY_PROJECTS}")

function(scenecolorview_install_for_enabled_projects)
    get_property(_projects GLOBAL PROPERTY SCENECOLORVIEW_CONFIGURED_PROJECTS)
    list(APPEND _projects ${LY_PROJECTS})
    if(NOT _projects AND EXISTS "${CMAKE_SOURCE_DIR}/project.json")
        list(APPEND _projects "${CMAKE_SOURCE_DIR}")
    endif()
    list(REMOVE_DUPLICATES _projects)
    foreach(_project IN LISTS _projects)
        file(REAL_PATH "${_project}" _path BASE_DIRECTORY "${CMAKE_SOURCE_DIR}")
        if(NOT EXISTS "${_path}/project.json")
            continue()
        endif()
        file(READ "${_path}/project.json" _json)
        string(JSON _name ERROR_VARIABLE _json_error GET "${_json}" project_name)
        if(_json_error)
            message(FATAL_ERROR "SceneColorView: cannot read project_name in ${_path}/project.json: ${_json_error}")
        endif()
        # This is the per-project, dependency-expanded list populated by O3DE's
        # ly_enable_gems, also used by its delayed runtime dependency setup.
        # Do not use directory inclusion, gem registration, or __NOPROJECT__ as consent.
        get_property(_enabled GLOBAL PROPERTY LY_DELAYED_ENABLE_GEMS_"${_name}")
        set(_install FALSE)
        foreach(_gem IN LISTS _enabled)
            if(_gem STREQUAL "SceneColorView" OR _gem STREQUAL "Gem::SceneColorView")
                set(_install TRUE)
            endif()
        endforeach()
        if(NOT _install)
            message(STATUS "SceneColorView: not enabled for ${_name}; project shader files left untouched")
            continue()
        endif()
        get_property(_python GLOBAL PROPERTY SCENECOLORVIEW_PYTHON_COMMAND)
        if(NOT _python)
            message(FATAL_ERROR "SceneColorView: O3DE LY_PYTHON_CMD is unavailable for enabled project ${_name}")
        endif()
        message(STATUS "SceneColorView: enabled for ${_name}; installing shared View SRG declarations with backups")
        execute_process(
            COMMAND ${_python} "${CMAKE_CURRENT_FUNCTION_LIST_DIR}/../Tools/integrate_viewsrg.py" --project "${_path}"
            RESULT_VARIABLE _result OUTPUT_VARIABLE _output ERROR_VARIABLE _error
        )
        if(NOT _result EQUAL 0)
            message(FATAL_ERROR "SceneColorView: View SRG setup failed for ${_name}.\n${_output}\n${_error}")
        endif()
        message(STATUS "SceneColorView: ${_output}")
        set_property(DIRECTORY "${CMAKE_SOURCE_DIR}" APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS
            "${_path}/project.json"
            "${CMAKE_CURRENT_FUNCTION_LIST_DIR}/../Tools/integrate_viewsrg.py"
            "${CMAKE_CURRENT_FUNCTION_LIST_DIR}/../Assets/ShaderLib/SceneColorView/ViewSrg.azsli"
        )
    endforeach()
endfunction()

cmake_language(DEFER DIRECTORY "${CMAKE_SOURCE_DIR}" CALL scenecolorview_install_for_enabled_projects)
